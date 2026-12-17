#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
gate_check.py — 基金看板 daily-update 提交前质检闸（2026-12-08 增加闸10）
=====================================================
每次 daily-update / weekly-refresh 生成内容后、git commit 前必须运行：

    python3 gate_check.py

退出码 0 = 通过，可以提交；退出码 1 = 拒绝提交，输出里会列出所有违规项。

硬闸（违反即拒绝）：
  闸0 marker / 闸1 header 区间 T-14 / 闸2 date-tag T-14 / 闸3 源链接黑名单
  闸6 指纹 / 闸7 元信息 / 闸8 摘要 / 闸9 禁止 iFind 停用声明与行情核数长文
  闸10 S3 只收 2-6 行真竞对动态，硬拦无例外说明的常规代销/恢复销售/发售公告
  闸11 S7 只收 6-8 条大事，四类标签 + 原文链接 + 日期倒序，剔除日常行情
  闸12 「推广费对账」必须有直接财务证据，禁止从产品费率/名单新闻过度推断

软闸（只告警不拒绝）：
  闸4 source-tag 与 URL 域名一致性（防"tag 写证券时报、URL 是 21财经"式错标）
  闸10 带 S3-EXCEPTION 原因的业务例外公告，仍需人工确认

幻觉防御（csrc 事件教训 2026-08-24 / 2026-09-04）：
  凡引用 csrc.gov.cn / gov.cn / amac.org.cn 等官方站点的卡片，写卡前必须 WebFetch
  源页面提取"日期：YYYY-MM-DD"，与卡片 date-tag 比对，差 >2 天即幻觉缝合，禁止写入。
  本脚本对这类域名做"存在性提醒"，强制人工确认（见闸5输出）。
"""
import re
import sys
from datetime import date, timedelta

HTML = 'index.html'
TODAY = date.today()

# ---------------- 黑名单（2026-08-24 全量审计固化） ----------------
DOMAIN_BLACKLIST = {
    'm.21jingji.com':   'JFE 493 拦截（21财经移动版）',
    '21jingji.com':     'JFE 493 拦截（21财经）',
    'stcn.com':         'JFE 拦截风险（证券时报官网）',
    'www.cls.cn':       'JFE 拦截风险（财联社）',
    'cls.cn':           'JFE 拦截风险（财联社）',
    'guba.eastmoney.com': '股吧 UGC（营销软文重灾区，非新闻源）',
    'yicai.com':        'JFE 拦截风险（第一财经）',
}
# 自媒体汇总页特征（URL 路径或页面类型）
SELF_MEDIA_PATTERNS = ['投资日报', '基金日报', '财经早报', '日报']

# 闸4 豁免表：已 WebFetch 实锤「域名确为该媒体官方账号/授权发布」的链接，非自媒体转载。
# 新增条目必须先在浏览器/WebFetch 打开确认页面标注了原创署名，再登记，并注明验证日期。
VERIFIED_TAG_DOMAIN_OK = {
    'https://news.qq.com/rain/a/20260906A09NCJ00':
        '2026-09-09 实锤：腾讯新闻内《财联社》官方账号（上海报业集团旗下，记者吴雨其）',
    'https://news.qq.com/rain/a/20260911A03C7200':
        '2026-09-11 实锤：腾讯新闻内《每日经济新闻》官方账号（记者肖芮冬，09-11 08:03 发布；'
        '含 NO.1 员工自购17只/NO.2 白盒固收+2.28万亿/NO.3 易方达4只TDR登陆泰交所/NO.5 上一交易日ETF复盘）',
    'https://news.qq.com/rain/a/20260912A02I9Q00':
        '2026-09-12 实锤：腾讯新闻内《上海证券报》社官方账号（记者陈玥，09-12 08:34 发布；'
        '含 50只新基开启募集/权益64%/发起式9只占36%/第二批摊余成本法债基13家上报）',
    'https://finance.china.com.cn/money/fund/20260911/6323965.shtml':
        '2026-09-14 实锤：中国网财经转载《上海证券报》原创署名（记者赵明超，2026-09-11 08:34；'
        '债券ETF总规模9504.38亿/近一月净流入571.78亿/53只/35只超百亿/47只机构持有超90%）',
    'https://cj.sina.com.cn/articles/view/2868676035/aafc85c301901xcm8':
        '2026-09-14 实锤：新浪财经《财经头条》转载财联社APP（2026-09-13 22:51）；'
        '三方非货5.40万亿首超银行5.33万亿、市占39.18% vs 38.67%、百强非货13.79万亿(+17.88%)',
    'https://finance.eastmoney.com/a/202609113872214751.html':
        '2026-09-12 实锤：东方财富转载《财联社》原创署名（记者周晓雅，09-11；第二批摊余成本法债基13家、'
        '63个月封闭期），并经中国基金报（记者方丽/陆慧婧）与上海证券报双源交叉验证',
    'https://finance.sina.com.cn/jjxw/2026-09-14/doc-inirtwin4912080.shtml':
        '2026-09-14 实锤：新浪财经 2026-09-14 07:43 转载《证券时报》e公司原稿（跳转引流迎来强监管 基金网络营销整改进入最后窗口期）；正文四维度评估/管理层签字/上海公募电商总监表态等细节另经上海证券报 09-09（cnstock 787642）交叉验证',
    'https://news.qq.com/rain/a/20260921A02KNV00':
        '2026-09-21 实锤：腾讯新闻内上海报业集团旗下《财联社》官方账号（记者陈永辉，09-21 08:36 发布；'
        '含 公募秋季策略会密集召开（建信9-21、汇丰晋信9-22、华宝×上交所重庆站）/四季度"再平衡"'
        '（AI由预期定价转向业绩验证）/汇添富袁建军·易方达林伟斌·建信蒋严泽与江映德·申万宏源傅静涛观点）',
    'https://news.qq.com/rain/a/20260916A03NEP00':
        '2026-09-16 实锤：腾讯新闻内《每日经济新闻》官方账号（记者叶峰、编辑肖芮冬，09-16 08:03 发布；'
        '含 NO.1 首批创业板算力ETF相继成立（天弘/华夏/易方达3家成立，国泰/大成/广发等7家在发或筹备，'
        '跟踪创业板算力基础设施指数50只标的）/NO.2 首批摊余成本法债基获批/NO.4 富国基金武磊观点）',
}

# 闸5 豁免：已 WebFetch 实锤「页面真实日期+标题」的官方站链接，不再重复告警
VERIFIED_OFFICIAL_URLS = {
    'https://www.amac.org.cn/xwfb/xhyw/202608/t20260828_28052.html':
        '2026-09-10 实锤：发布日期 2026-08-28，《以建设一流投资机构的使命担当 奋力推动基金行业高质量发展》'
        '（华东研讨交流会，8/26 上海，含销售业务专委会成立）',
    'https://www.amac.org.cn/zlgl/sljg/sljgclgg/202609/t20260907_28070.html':
        '2026-09-10 实锤：发布日期 2026-09-07，《关于请江西福乐投资管理有限公司等9家私募基金管理人'
        '主动联系协会的公告》（中基协字〔2026〕296号，落款 2026-09-04）',
    'https://www.csrc.gov.cn/csrc/c101928/c7658121/content.shtml':
        '2026-09-12 实锤：〔2026〕40号《行政处罚决定书》，当事人陈广华（粉丝超103万自媒体账号）'
        '编造传播虚假税率调整信息、罚款20万元；决定书发文日期 2026-08-18，证监会官网 09-11 集中公布 37—40 号',
    'https://www.amac.org.cn/zlgl/jlcf/scfjg/202609/P020260911598570378611.pdf':
        '2026-09-14 实锤：中基协处分〔2026〕124号《纪律处分决定书（台州沃源私募基金管理有限公司）》，'
        '协会自律管理-纪律处分栏 2026-09-11 挂网（同日另发徐铭崎/谢灵俊/金佩君 3 份个人处分书）。'
        '注：该 PDF 为扫描件无文字层，WebFetch/文本抽取不可读，事实取自官方文书索引全文与协会挂网日期，'
        '「取消会员资格+撤销管理人登记」另经财联社(09-13)交叉验证；机构处分为 124 号、徐铭崎为 127 号',
    'https://www.csrc.gov.cn/zhejiang/c103950/c7546445/content.shtml':
        '2026-09-14 实锤：浙江证监局《行政处罚决定书〔2025〕8号（台州沃源、徐铭崎）》，落款 2025-03-18、'
        '官网发文日期 2025-03-24；机构责令改正+警告+罚款60万元、徐铭崎警告+罚款10万元×2=20万元，合计80万元',
    'https://www.csrc.gov.cn/zhejiang/c103952/c7662900/content.shtml':
        '2026-10-09 实锤：浙江证监局 2026-10-08 出具警示函——浙江冠金投资管理有限公司（未依约召开合伙人会议/'
        '未依约履行信息披露义务/从事与私募无关业务，违《私募投资基金监督管理暂行办法》令105号 第四条第一款、第二十四条），'
        '法定代表人兼总经理、执行董事宋晋徽负主要责任同被警示；均须15个工作日内提交书面报告。'
        '注：该页仅载机构决定全文，责任人宋晋徽与杭州复投案的详情取自北京商报 10-08 报道（腾讯新闻转载）',
    'https://www.amac.org.cn/xwfb/tzgg/202609/t20260924_28121.html':
        '2026-09-25 实锤：中基协 2026-09-24 挂网《关于就〈基金从业资格考试管理细则（修订征求意见稿）〉'
        '公开征求意见的通知》（中基协字〔2026〕326号，落款 2026-09-23，反馈截止 2026-10-15，'
        '修订后共八章四十九条）；另经新浪财经 2026-09-24 报道交叉验证',
    'https://www.csrc.gov.cn/csrc/c101981/c7663407/content.shtml':
        '2026-10-12 实锤：证监会《关于就〈公开募集证券投资基金运作管理办法（征求意见稿）〉及配套规则'
        '公开征求意见的通知》，落款 2026年10月9日，意见反馈截止时间 2026年11月8日；'
        '一并征求意见的还有《关于实施〈运作管理办法〉有关问题的规定》与《证券投资基金信息披露内容与格式准则第6号'
        '〈基金合同的内容与格式〉》；门槛 2亿元/2亿份→5000万元/5000万份 另经上海证券报·中国证券网（cnstock 800227，'
        '2026-10-10 07:59，记者汤立斌）与中国经济网·中国证券报（2026-10-10 09:29）双源交叉验证',
    'https://www.csrc.gov.cn/csrc/c101981/c7656693/content.shtml':
        '2026-09-14 实锤：证监会《私募投资基金募集监督管理办法（征求意见稿）》公开征求意见通知，'
        '发文日期 2026-09-04，反馈截止 2026-10-04，共七章四十五条；'
        '另经人民网 2026-09-05 报道交叉验证（finance.people.com.cn/n1/2026/0905/c1004-40793021.html）',
    'https://www.sac.net.cn/hydt/202609/t20260930_82411.html':
        '2026-10-05 实锤：中国证券业协会 2026-09-30 转载《证券时报》原稿《金融产品网销新规今起实施 券商完成三方渠道评估》，'
        'URL 自带 /202609/ 日期；含 券商已完成三方渠道评估、国元证券四项整改（官网公示合作第三方互联网平台信息与营销号段／'
        '修订第三方合作管理办法／开户前置页改造并设置强制阅读时间／排查存量渠道暂停不合格项）、'
        '华鑫证券「个人化流量化即时转化 → 机构化规范化持续服务」引语',
    'https://www.amac.org.cn/xwfb/tzgg/202610/t20261016_28171.html':
        '2026-10-16 实锤：中基协 2026-10-16 挂网《关于发布〈基金从业人员后续职业培训大纲（2026年度修订）〉'
        '的通知》（中基协字〔2026〕341号，落款 2026年10月13日，自发布之日起施行）',
    'https://epaper.cs.com.cn/zgzqb/html/2026-09/30/nw.D110000zgzqb_20260930_6-B007.htm':
        '2026-10-05 实锤：中国证券报电子版 2026-09-30 6-B007 版银河基金公告原文——自 2026-09-30 起'
        '银河铭忆3个月定期开放债券型发起式证券投资基金新增招商银行为代销机构并开通定投业务，定投起始金额 1 元，'
        '公告落款 2026年9月30日',
    'https://www.csrc.gov.cn/csrc/c100028/c7668092/content.shtml':
        '2026-11-03 实锤：证监会官网 2026-11-02 发布《中国证监会有关部门负责人就近期稳市场稳预期'
        '相关工作答记者问》（页面标注「日期：2026-11-02 来源：证监会」）；含 第三批互换便利31家'
        '证券公司和基金管理公司、申请额度超1000亿元、近日开始操作，前两批28家合计1050亿元，'
        '902家上市公司披露1110单回购增持贷款、申请贷款额度上限累计约4400亿元，'
        '今年前10个月645家披露700单2377亿元回购计划（回购注销1150亿元占比近50%）、747家实际实施'
        '回购1345亿元，2026年1月融资保证金比例由80%提高至100%，2025年初至2026年9月底权益类基金'
        '规模由8.6万亿元增至10.3万亿元、增幅19.8%；另经上海证券报·中国证券网（cnstock 822776，'
        '2026-11-02 21:49，记者梁银妍、汤立斌）全文交叉验证',
    'https://www.csrc.gov.cn/csrc/c100028/c7677230/content.shtml':
        '2026-12-15 实锤：证监会官网 2026-12-14 发布《中国证监会党委传达学习贯彻中央经济工作会议精神》'
        '（页面标注「日期：2026-12-14 来源：证监会」）；含 深入推进公募基金改革、加快推动修改基金法、'
        '健全并落实私募基金「1+N+X」制度体系、支持中央汇金公司发挥类「平准基金」功能',
    'https://www.amac.org.cn/xwfb/tzgg/202610/t20261022_28187.html':
        '2026-10-26 实锤：中基协 2026-10-22 挂网《关于〈证券投资基金停牌股票投资估值指引〉等八项自律规则'
        '征求意见的通知》（中基协字〔2026〕349号，落款 2026年10月19日，反馈截止 2026年10月30日）；'
        '修订对象含停牌股票估值、黄金ETF、港股通、FOF、流通受限股票/信用衍生品、固定收益品种、私募非上市股权等八项',
    'https://www.amac.org.cn/xwfb/xhyw/202612/t20261215_28283.html':
        '2026-12-16 实锤：页面标注「日期：2026-12-15」，中基协《召开基金行业绿色与可持续投资专业委员会'
        '成立暨第一次工作会议》（上海，含「规范为先、客户为本、功能为要、创新为基」四项履职要求）',
    'https://www.amac.org.cn/xwfb/xhyw/202612/t20261216_28291.html':
        '2026-12-17 实锤：页面标注「日期：2026-12-16」，中基协《召开行业形势分析系列座谈会》'
        '（北京上海多场，2027年一流投资机构/一流行业协会建设、国办54号文与三年行动方案、深入推进公募基金改革）',
}

# source-tag 媒体名 -> 允许的域名（防错标）
TAG_DOMAIN_MAP = {
    '证券时报':   ['stcn.com'],          # 但 stcn 本身在黑名单——出现即双重违规
    '中国证券报': ['cs.com.cn', 'gu.qq.com', 'so.html5.qq.com', 'finance.sina'],
    '上海证券报': ['cnstock.com', 'sac.net.cn', 'finance.sina'],
    '中国基金报': ['chnfund.com', 'so.html5.qq.com', 'finance.sina'],
    # mrjjxw.com = 每经"券商基金早参"自有域（2026-09-08 WebFetch 实锤：每经记者彭水萍署名）
    '每日经济新闻': ['nbd.com.cn', 'mrjjxw.com', 'so.html5.qq.com'],
    '财联社':     ['cls.cn', 'so.html5.qq.com', '163.com'],
    '证监会':     ['csrc.gov.cn'],
    '中国基金业协会': ['amac.org.cn'],
    '证券业协会': ['sac.net.cn'],
}

# 官方站点——幻觉重灾区，强制人工确认（闸5）
OFFICIAL_DOMAINS = ['csrc.gov.cn', 'gov.cn', 'amac.org.cn', 'sac.net.cn', 'pbc.gov.cn']

# 闸10：S3 防「常规公告流水账」回潮（2026-12-08 用户定调）
S3_ROUTINE_DOMAINS = ('epaper.cs.com.cn', 'paper.cnstock.com', 'epaper.zqrb.cn')
S3_ROUTINE_WORDS = (
    '新增销售机构', '新增代销机构', '恢复销售', '发售公告', '销售机构办理',
    '代销机构', '咨询途径', '募集规模上限', '最低认购金额', '认购费率', '申购费率',
)
S3_BOILERPLATE = (
    '同版两篇', '同版三篇', '同版另', '位次只是', '本行不推断', '本行不作推断',
)


def check_s3_announcements(src):
    """返回 S3 专项硬错误与软告警；业务例外必须在行内写 S3-EXCEPTION 原因。"""
    errors, warns = [], []
    p1, p2 = src.find('Section 3'), src.find('Section 4')
    if p1 < 0 or p2 <= p1:
        return ['[闸10] 无法定位 Section 3 / Section 4 边界'], warns
    s3 = src[p1:p2]
    i1, i2 = s3.find('<tbody>'), s3.find('</tbody>')
    if i1 < 0 or i2 <= i1:
        return ['[闸10] S3 缺少完整 <tbody>'], warns
    rows = re.findall(r'<tr>.*?</tr>', s3[i1:i2], re.S)
    if not 2 <= len(rows) <= 6:
        errors.append(f'[闸10] S3 当前 {len(rows)} 行，应为 2-6 行；有事才上表，不固定凑满 5 家')
    for idx, row in enumerate(rows, 1):
        text = re.sub(r'<[^>]+>', '', row)
        boiler = [p for p in S3_BOILERPLATE if p in text]
        if boiler:
            errors.append(
                f'[闸10] S3 第{idx}行残留公告防错套话「{", ".join(boiler)}」；'
                f'请改成结论 + 业务拆解 + 可落地的腾安启示'
            )
        is_routine = any(d in row for d in S3_ROUTINE_DOMAINS) and any(w in text for w in S3_ROUTINE_WORDS)
        if not is_routine:
            continue
        if 'S3-EXCEPTION:' in row:
            reason = row.split('S3-EXCEPTION:', 1)[1].split('-->', 1)[0].strip()
            warns.append(
                f'[闸10] S3 第{idx}行属于公告类业务例外，登记原因「{reason or "未填写"}」；'
                f'请确认是独家首发/T类/明确费率数字/竞对与腾安对照之一'
            )
        else:
            errors.append(
                f'[闸10] S3 第{idx}行疑似常规代销/恢复销售/发售公告，不属于竞对经营动态。'
                f'如确属业务例外，必须在该 <tr> 内写 <!-- S3-EXCEPTION: 具体原因 -->，否则换稿'
            )
    return errors, warns


def check_s7_timeline(src):
    """S7 近14天大事轴：6-8 条、四类标签、原文链接、日期倒序，不收日常行情。"""
    errors = []
    p1 = src.find('Section 7')
    if p1 < 0:
        return ['[闸11] 无法定位 Section 7']
    s7 = src[p1:]
    if '<span class="section-title">近14天大事轴</span>' not in s7:
        errors.append('[闸11] S7 标题应为「近14天大事轴」')
    pattern = re.compile(
        r'<div class="timeline-item">\s*'
        r'<div class="timeline-dot [^"]+"></div>\s*'
        r'<div class="timeline-date">([^<]+)</div>\s*'
        r'<div class="timeline-title">(.*?)</div>\s*</div>', re.S
    )
    items = pattern.findall(s7)
    total = s7.count('class="timeline-item"')
    if not 6 <= total <= 8:
        errors.append(f'[闸11] S7 当前 {total} 条，应为 6-8 条；只收大事，不凑每日摘要')
    if len(items) != total:
        errors.append(f'[闸11] S7 结构异常：识别 {len(items)}/{total} 条；每条仅保留 dot/date/title 三个直接元素')
    dates, titles = [], []
    for idx, (ds, body) in enumerate(items, 1):
        try:
            dt = date.fromisoformat(ds)
            dates.append(dt)
            if not TODAY - timedelta(days=14) <= dt <= TODAY:
                errors.append(f'[闸11] S7 第{idx}条日期 {ds} 超出 T-14 或晚于今天')
        except ValueError:
            errors.append(f'[闸11] S7 第{idx}条日期格式错误：{ds}，应为 YYYY-MM-DD')
        if not re.search(r'<span class="timeline-type">(监管|行业|公司|产品)</span>', body):
            errors.append(f'[闸11] S7 第{idx}条缺少「监管/行业/公司/产品」类型标签')
        if not re.search(r'<a href="https?://[^"]+" target="_blank">[^<]+</a>', body):
            errors.append(f'[闸11] S7 第{idx}条缺少可点击原文链接')
        title = re.sub(r'<[^>]+>', '', body).strip()
        title = re.sub(r'^(监管|行业|公司|产品)', '', title).strip()
        titles.append(title)
        if re.match(r'^(沪指|恒指|纳指|道指|标普500)', title):
            errors.append(f'[闸11] S7 第{idx}条「{title}」属于日常行情，应留在 S6，不进入大事轴')
    if len(dates) == len(items) and dates != sorted(dates, reverse=True):
        errors.append('[闸11] S7 必须按日期倒序排列')
    if len(titles) != len(set(titles)):
        errors.append('[闸11] S7 存在重复事件标题')
    return errors


def check_finance_evidence(src):
    """凡写「推广费对账」，同一卡片/行附近必须留 FINANCE-EVIDENCE 直接证据。"""
    errors = []
    for m in re.finditer('推广费对账', src):
        context = src[max(0, m.start() - 700):m.end() + 700]
        if 'FINANCE-EVIDENCE:' not in context:
            errors.append(
                '[闸12] 出现「推广费对账」但无直接财务证据。产品管理费/托管费/申购费/'
                '销售服务费、代销名单或产品规模本身均不足以关联对账；请删除该表述。'
                '只有原文明确渠道分成/结算/对账金额或管理人正式渠道费用通知时才可保留，'
                '并在同一卡片或行内写 <!-- FINANCE-EVIDENCE: 原文依据 -->'
            )
    return errors


def main():
    src = open(HTML, encoding='utf-8').read()
    errors, warns = [], []

    # ============ 闸0：daily-update marker 必须等于今天 ============
    # 背景：marker 停更已复发 5 次（09-03/09-08/09-09/09-11/09-14），
    # 原因都是主任务把 marker 放在最后一步、中途崩溃。此闸把「marker 未更新」
    # 从「静默故障」变成「提交前硬失败」，迫使写卡流程第一步就改 marker。
    m = re.search(r'<!-- daily-update: (\d{4}-\d{2}-\d{2}) -->', src)
    if not m:
        errors.append('[闸0] 未找到 <!-- daily-update: YYYY-MM-DD --> 标记')
    else:
        mk = date.fromisoformat(m.group(1))
        if mk < TODAY:
            errors.append(
                f'[闸0] daily-update marker 停在 {mk}，未更新到今天 {TODAY}\n'
                f'       → 把 marker 更新放在写卡流程第一步，不要留到最后'
            )
        elif mk > TODAY:
            errors.append(f'[闸0] daily-update marker {mk} 晚于今天 {TODAY}（日期写错）')

    # ============ 闸1：header 数据区间 ============
    m = re.search(r'数据区间：(\d{4})\.(\d{2})\.(\d{2})\s*—\s*(\d{4})\.(\d{2})\.(\d{2})', src)
    if not m:
        errors.append('[闸1] header 数据区间角标缺失或格式错误')
    else:
        y1, mo1, d1, y2, mo2, d2 = map(int, m.groups())
        lo, hi = date(y1, mo1, d1), date(y2, mo2, d2)
        # 上端点：允许今天或昨天（早上跑时今日新闻未出全）
        if hi not in (TODAY, TODAY - timedelta(days=1)):
            errors.append(f'[闸1] header 上端点 {hi} 不是今天/昨天（{TODAY}）——区间没联动更新')
        expect_lo = hi - timedelta(days=14)
        if lo != expect_lo:
            errors.append(f'[闸1] header 下端点 {lo} != 上端点-14天（应为 {expect_lo}）——T-14 未生效')

    # ============ 闸2：date-tag T-14 ============
    t14 = TODAY - timedelta(days=14)
    for m in re.finditer(r'<span class="date-tag">(\d{2})-(\d{2})</span>', src):
        mo, d = int(m.group(1)), int(m.group(2))
        try:
            dt = date(TODAY.year, mo, d)
        except ValueError:
            errors.append(f'[闸2] 非法日期标签 {mo:02d}-{d:02d}')
            continue
        if dt < t14:
            idx = m.start()
            before = src[max(0, idx - 3000):idx]
            titles = re.findall(r'<div class="card-title">([^<]+)</div>', before)
            t = titles[-1][:50] if titles else '?'
            # 带"调研延续"标注的是有意保留的历史卡，降级为告警
            after = src[m.end():m.end() + 200]
            if '调研延续' in after:
                warns.append(f'[闸2] {dt} 超T-14但带"调研延续"标注（{t}）——确认是有意保留')
            else:
                errors.append(f'[闸2] date-tag {dt} 超 T-14（边界 {t14}）：{t}')

    # ============ 闸3：源链接黑名单 ============
    urls = re.findall(r'href="(https?://[^"]+)"', src)
    for u in urls:
        dom = re.search(r'https?://([^/"]+)', u).group(1)
        for bad, reason in DOMAIN_BLACKLIST.items():
            if bad in dom:
                errors.append(f'[闸3] 黑名单域名 {dom}（{reason}）：{u[:70]}')
        for pat in SELF_MEDIA_PATTERNS:
            if pat in u:
                warns.append(f'[闸3] 疑似自媒体汇总页：{u[:70]}')

    # ============ 闸4（软）：source-tag 与域名一致性 ============
    for m in re.finditer(r'href="(https?://[^"]+)"[^>]*><span class="source-tag">([^<]+)</span>', src):
        u, tag = m.groups()
        dom = re.search(r'https?://([^/"]+)', u).group(1)
        tag_name = re.sub(r'[·\s].*$', '', tag)  # "中国基金报·08-23" -> "中国基金报"
        # 已 WebFetch 实锤：域名确为 tag 所指媒体的官方账号/授权发布，非自媒体转载 → 豁免
        if any(u.startswith(ok) for ok in VERIFIED_TAG_DOMAIN_OK):
            continue
        if tag_name in TAG_DOMAIN_MAP:
            allowed = TAG_DOMAIN_MAP[tag_name]
            if not any(a in dom for a in allowed):
                warns.append(f'[闸4] source-tag "{tag_name}" 与域名 {dom} 不匹配：{u[:60]}')

    # ============ 闸5（提醒）：官方站点幻觉防御 ============
    official_hits = [u for u in urls if any(od in u for od in OFFICIAL_DOMAINS)]
    unverified = [u for u in official_hits if u not in VERIFIED_OFFICIAL_URLS]
    if unverified:
        warns.append('[闸5] 以下官方站链接必须已 WebFetch 验证过页面真实日期（防 csrc 幻觉缝合）：')
        for u in unverified:
            warns.append(f'       - {u[:80]}')
    verified_n = len(official_hits) - len(unverified)
    if verified_n:
        print(f'ℹ️  [闸5] {verified_n} 条官方站链接已在 VERIFIED_OFFICIAL_URLS 实锤，跳过告警')

    # ============ 闸6：content-fingerprint 必须对应当日 S0 卡标题 ============
    # 背景：fingerprint 停在前一天已复发 3 次（09-11/09-14/09-15），主任务重写了卡片
    # 却忘了同步 meta。此闸把「指纹过期」从静默故障变成提交前硬失败。
    # 判据：指纹按 | 分段，每段前 4 字必须能在当日 S0 某张卡标题里找到。
    m = re.search(r'<meta name="content-fingerprint" content="([^"]*)">', src)
    if not m:
        errors.append('[闸6] 未找到 <meta name="content-fingerprint">')
    else:
        fps = [x for x in m.group(1).split('|') if x.strip()]
        s0 = src[src.find('Section 0'):src.find('Section 1')]
        titles = re.findall(r'<div class="card-title[^>]*>(.*?)</div>', s0, re.S)
        titles = [re.sub(r'<[^>]+>', '', t) for t in titles]
        if len(fps) != len(titles):
            errors.append(
                f'[闸6] fingerprint 段数 {len(fps)} != S0 卡数 {len(titles)}'
                f'（指纹：{m.group(1)}）'
            )
        for seg in fps:
            key = seg.strip()[:4]
            if not any(key in t for t in titles):
                errors.append(
                    f'[闸6] fingerprint 段「{seg}」在今日 S0 标题中找不到对应卡'
                    f'——指纹疑似停留在旧的一天，请同步为当日 S0 四事件'
                )

    # ============ 闸7：head 元信息完整性 ============
    # 背景：2026-09-25 兜底审计发现 <meta name="viewport"> 的 content 被写成了
    # description 文本（历史遗留，至少自 09-23 起存在），导致移动端视口失效、
    # 页面在手机上按桌面宽度缩放渲染。此闸把「viewport 被污染」变成硬失败。
    m = re.search(r'<meta name="viewport" content="([^"]*)">', src)
    if not m:
        errors.append('[闸7] 未找到 <meta name="viewport">')
    elif 'width=device-width' not in m.group(1):
        errors.append(
            f'[闸7] viewport content 被污染（现为「{m.group(1)[:40]}」），'
            f'应为 width=device-width, initial-scale=1.0'
        )
    nv = src.count('name="viewport"')
    if nv != 1:
        errors.append(f'[闸7] name="viewport" 出现 {nv} 次（应为 1 次）')

    # ============ 闸8：meta description 必须对应当日 S0 事件 ============
    # 背景：description 停留在前一天已复发 5 次（09-30/10-01/10-02/10-06/10-09）——
    # 主任务/兜底重写了 S0 卡片却漏同步 description，导致 SEO 摘要与页面内容脱节。
    # 判据：description 按 | 分段，前 N 段（N = S0 卡数）每段的前 4 字必须能在
    # 当日 S0 某张卡标题里找到；末段为行情段（沪指…收…），不参与比对。
    m = re.search(r'<meta name="description" content="([^"]*)">', src)
    if not m:
        errors.append('[闸8] 未找到 <meta name="description">')
    else:
        dsegs = [x.strip() for x in m.group(1).split('|') if x.strip()]
        s0 = src[src.find('Section 0'):src.find('Section 1')]
        titles = re.findall(r'<div class="card-title[^>]*>(.*?)</div>', s0, re.S)
        titles = [re.sub(r'<[^>]+>', '', t) for t in titles]
        mfp = re.search(r'<meta name="content-fingerprint" content="([^"]*)">', src)
        nfp = len([x for x in mfp.group(1).split('|') if x.strip()]) if mfp else len(titles)
        need = nfp
        if len(dsegs) < need:
            errors.append(
                f'[闸8] description 段数 {len(dsegs)} < S0 事件数 {need}（现为「{m.group(1)[:50]}」）'
            )
        for seg in dsegs[:need]:
            key = seg[:4]
            if not any(key in t for t in titles):
                errors.append(
                    f'[闸8] description 段「{seg[:20]}」在今日 S0 标题中找不到对应卡'
                    f'——description 疑似停留在旧的一天，请同步为当日 S0 事件'
                )

    # ============ 闸9：禁止停用的 iFind 声明 / 页面内核数长文 ============
    # 2026-11-25：iFind 永久停用，页面不得再写额度声明。
    # 2026-12-08：S6 数字统一取腾讯自选股历史行情；核对过程只写 memory.md。
    # 当日主源与兜底均失败时只显示一句异常提示，不展示历史冲突或逐项核数过程。
    stale_patterns = [
        'iFind 口径说明', 'MCP 账户请求用量已耗尽', '未使用 MCP 数据',
        '用量已耗尽', '行情加减自检',
        '不确定项说明（请逐条确认后再使用本页数据）', '历史基数冲突', '不引用、不取舍、不反推',
    ]
    for pat in stale_patterns:
        if pat in src:
            errors.append(
                f'[闸9] 页面残留停用/冗长核数表述「{pat}」——请删除该段；'
                f'核对证据只写 automations/git/memory.md，当日异常仅保留一句提示'
            )

    # ============ 闸10：S3 防常规公告流水账回潮 ============
    s3_errors, s3_warns = check_s3_announcements(src)
    errors.extend(s3_errors)
    warns.extend(s3_warns)

    # ============ 闸11：S7 近14天大事轴 ============
    errors.extend(check_s7_timeline(src))

    # ============ 闸12：推广费对账必须有直接财务证据 ============
    errors.extend(check_finance_evidence(src))

    # ============ 输出 ============
    print(f'===== gate_check @ {TODAY} =====')
    for w in warns:
        print(f'⚠️  {w}')
    for e in errors:
        print(f'❌ {e}')
    if errors:
        print(f'\n拒绝提交：{len(errors)} 个硬违规。修复后重跑。')
        sys.exit(1)
    print(f'\n✅ 硬闸全部通过（闸0 marker / 闸1 区间 / 闸2 T-14 / 闸3 黑名单 / '
          f'闸6 指纹 / 闸7 元信息 / 闸8 摘要 / 闸9 停用与核数长文 / 闸10 S3 公告流水账 / 闸11 S7 大事轴 / 闸12 财务关联证据，'
          f'{len(warns)} 条告警需人工确认）')
    sys.exit(0)

if __name__ == '__main__':
    main()
