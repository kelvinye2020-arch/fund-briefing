# -*- coding: utf-8 -*-
"""2026-12-17 基金行业资讯看板每日更新：meta/Stats/S0/S2/S4/S6/S7。
两阶段：全套断言通过后才写盘（先 encode 再二进制写）。"""
import io, re, sys
from datetime import date, timedelta

P = r'c:\Users\kelvinyye\WorkBuddy\20260314103829\index.html'
raw = io.open(P, 'rb').read()
s = raw.decode('utf-8')
orig = s
TODAY = date.today()
assert str(TODAY) == '2026-12-17', TODAY
T14 = TODAY - timedelta(days=14)
assert str(T14) == '2026-12-03'

def dv(x):
    return (x.count('<div'), x.count('</div>'))

def R(x, old, new, label):
    assert x.count(old) == 1, 'ANCHOR %s count=%d' % (label, x.count(old))
    return x.replace(old, new, 1)

def step(name, fn, exp=(0, 0)):
    global s
    b = dv(s)
    s = fn(s)
    a = dv(s)
    d = (a[0] - b[0], a[1] - b[1])
    print('STEP %-10s div %d/%d -> %d/%d drift %s (expect %s)' % (name, b[0], b[1], a[0], a[1], d, exp))
    assert d == exp, 'DRIFT %s %s != %s' % (name, d, exp)
    assert a[0] == a[1], 'DIV IMBALANCE after %s' % name

def card_end(x, start):
    gt = x.find('>', start)
    depth = 1
    for m in re.finditer(r'<div[^>]*>|</div>', x[gt + 1:]):
        if m.group(0).startswith('</'):
            depth -= 1
            if depth == 0:
                return gt + 1 + m.start()
        else:
            depth += 1
    raise AssertionError('card_end failed')

# ============ 0. marker / badge / description / fingerprint / context ============
def meta(x):
    badge = '📅 数据区间：%s — %s（每日更新）' % (
        (TODAY - timedelta(days=14)).strftime('%Y.%m.%d'), TODAY.strftime('%Y.%m.%d'))
    assert badge == '📅 数据区间：2026.12.03 — 2026.12.17（每日更新）'
    x, n = re.subn(r'<!-- daily-update: \d{4}-\d{2}-\d{2} -->',
                   '<!-- daily-update: 2026-12-17 -->', x, count=1)
    assert n == 1
    x, n = re.subn(r'📅 数据区间：\d{4}\.\d{2}\.\d{2} — \d{4}\.\d{2}\.\d{2}（每日更新）',
                   badge, x, count=1)
    assert n == 1
    desc = ('公募基金T类份额密集落地·83家管理人2174只基金·投顾定价重塑|'
            '社保基金托管人范围扩至其他金融机构·实缴资本80亿元门槛|'
            '年底再迎分红热潮·12月以来403只基金合计168.74亿元|'
            '募集期先延长后缩短·新基金择时打法|'
            '沪指12月16日收3622.14点跌0.15%·恒指21956.81跌0.77%·纳指23448.50涨1.48%')
    x, n = re.subn(r'<meta name="description" content="[^"]*">',
                   '<meta name="description" content="%s">' % desc, x, count=1)
    assert n == 1
    x, n = re.subn(r'<meta name="content-fingerprint" content="[^"]*">',
                   '<meta name="content-fingerprint" content="公募基金|社保基金|年底再迎|募集期先">', x, count=1)
    assert n == 1
    x = R(x, '<span class="section-context">12月16日 · 4条今日要闻</span>',
          '<span class="section-context">12月17日 · 4条今日要闻</span>', 'context')
    return x
step('meta', meta)

# ============ 1. Stats Bar ============
STATS_OLD = '''    <div class="stats-bar">
    <div class="stat-card">
      <div class="stat-number">3627.56</div>
      <div class="stat-label">沪指12-15收盘·跌0.14%·科创综指涨0.67%（腾讯自选股历史行情，12月15日）</div>
      <div class="stat-change down">▼ 沪深两市成交13515亿元·缩量1380亿元·人形机器人走强</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">351只</div>
      <div class="stat-label">个人养老金基金数量·首批129只增至351只（经济参考报，12月16日）</div>
      <div class="stat-change neutral">▲ Y份额持有人297.39万户·截至2026年二季度末</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">38.34%</div>
      <div class="stat-label">纳指科技ETF景顺溢价率·12月16日停牌至10:30（金十数据，12月16日）</div>
      <div class="stat-change neutral">▲ 共7只美股指数ETF同日停牌至10:30</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">10万亿元</div>
      <div class="stat-label">基构通上线十年累计交易额·服务600余家机构（上海证券报，12月16日）</div>
      <div class="stat-change neutral">▲ 近7万个机构账户·150余家公募管理人</div>
    </div>

  </div>'''
STATS_NEW = '''    <div class="stats-bar">
    <div class="stat-card">
      <div class="stat-number">3622.14</div>
      <div class="stat-label">沪指12-16收盘·跌0.15%·科创综指涨0.10%（腾讯自选股历史行情，12月16日）</div>
      <div class="stat-change down">▼ 沪深两市成交14017亿元·放量502亿元·CPO与人形机器人走强</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">2174只</div>
      <div class="stat-label">增设T类份额基金数量·截至12月11日·83家管理人（上海证券报，12月17日）</div>
      <div class="stat-change neutral">▲ 管理费按原费率60%计取·免认申购费</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">168.74亿元</div>
      <div class="stat-label">12月以来公募分红·截至12月16日·403只基金（中国证券报，12月17日）</div>
      <div class="stat-change neutral">▲ 年内累计超1700亿元·超2800只基金</div>
    </div>
    <div class="stat-card">
      <div class="stat-number">80亿元</div>
      <div class="stat-label">社保基金托管人实缴资本门槛·2027年1月1日施行（证券时报·中证网，12月17日）</div>
      <div class="stat-change neutral">▲ 现行5家银行托管·首次纳入其他金融机构</div>
    </div>

  </div>'''
step('stats', lambda x: R(x, STATS_OLD, STATS_NEW, 'stats-bar'))

# ============ 2. S0 四卡（全 T+0 12-17；本期无 P0 → 移除 action-box -3/-3） ============
CARD1 = '''      <!-- S0 Card 1 (12-17 P1) -->
      <div class="card p1">
        <div class="card-top">
          <div class="card-title">🟡 公募基金T类份额密集落地·83家2174只·投顾服务定价重塑</div>
          <div class="card-meta">
            <span class="priority-tag important">P1 重要关注</span>
            <span class="date-tag">12-17</span>
          </div>
        </div>
        <div class="card-body">
上海证券报<b>2026年12月17日</b>刊发（记者刘暄；新华财经同日全文转载）。<br><b>集中落地期：</b>T类份额是公募基金针对<b>基金投资顾问业务</b>、为个人投资者单独设立的基金份额类别，核心在于把底层产品费用与上层投顾服务收费切割开，让投顾机构收入来源于客户。Wind数据显示，<b>截至12月11日</b>已有<b>83家管理人</b>完成旗下存量基金T类份额增设，其中<b>79家基金公司、4家券商资管</b>，涉及<b>2174只基金</b>，覆盖债券型、混合型、股票型、指数型、ETF联接、QDII、LOF等品类。<br><b>首批扩容名单：</b>11月27日嘉实基金公告自11月30日起对旗下<b>60只</b>基金增设T类份额，同日招商基金对<b>63只</b>基金增设；11月28日南方基金公告<b>108只</b>产品增设；11月30日建信基金对<b>23只</b>基金增设T类份额，同日易方达、博时、广发、富国、南方、汇添富、中欧、万家等集中披露类似公告。华泰柏瑞12月11日公告，华泰柏瑞中证全指自由现金流ETF联接基金T类份额自<b>12月15日</b>起开放日常申赎、转换与定投。<br><b>费率与时间表：</b>T类份额<b>免收（认）申购费与客户维护费</b>，管理费原则上按原有管理费的<b>60%</b>计取，销售服务费不得高于同只基金其他份额类别，赎回费按《公开募集证券投资基金销售费用管理规定》执行。按最新要求，<b>2027年1月1日起</b>新策略、存量策略组合调仓应使用T类份额；<b>2027年2月15日起</b>存量策略新增资金（含定投）也应使用；<b>历史底仓不强制切换</b>。建信基金、易方达财富、盈米基金、广发基金等受访机构认为，投顾服务定价逻辑由此重塑，配置能力与陪伴成色将决定业务走多远。<br><b>口径提示：</b>83家／2174只是<b>截至12月11日已完成增设</b>的口径，不是全市场基金总数或投顾客户数；60只／63只／108只／23只是各家公司<b>单批公告</b>只数，不可相加当作行业总量；管理费60%是<b>原则上按原管理费计取</b>的比例，不是全市场降费幅度；免收（认）申购费与客户维护费、销售服务费上限属T类份额专属安排，不适用于A／C类份额；两个时间节点针对新增业务、调仓与新增资金，历史底仓不强制切换；机构表述属受访观点，不构成投资建议。<br><b>对腾安启示：</b>须按两个节点倒排T类份额的代销上架、费率展示、交易清算与投顾账户打标改造，逐只维护「普通份额↔T类份额」映射关系；对客说明要讲清T类份额仅适用于投顾业务个人投资者、费用结构与普通份额的差异及切换摩擦成本，不得把「管理费60%」写成对全部客户的新费率，也不得以降费为噱头引导客户换份额或频繁申赎。
        </div>
        <div class="card-footer">
          <a href="https://www.cnfin.com/gs-lb/detail/20261217/4510188_1.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华财经·上海证券报·12-17</span></a>
          <a href="https://finance.sina.com.cn/roll/2026-12-17/doc-inkekxit1554529.shtml" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新浪财经·上海证券报·12-17</span></a>
          <span class="impact-tag high">影响：高</span>
        </div>
      </div>
'''
CARD2 = '''      <!-- S0 Card 2 (12-17 P1) -->
      <div class="card p1">
        <div class="card-top">
          <div class="card-title">🟡 社保基金托管人纳入非银机构·五大行格局或生变</div>
          <div class="card-meta">
            <span class="priority-tag important">P1 重要关注</span>
            <span class="date-tag">12-17</span>
          </div>
        </div>
        <div class="card-body">
中证网<b>2026年12月17日08:55</b>刊发（记者刘艺文，原载证券时报）。<br><b>制度破冰：</b>《全国社会保障基金境内投资管理办法》由财政部、人力资源社会保障部以<b>第117号令</b>发布，<b>自2027年1月1日起施行</b>。办法在托管人专章把托管人释义为「接受社保基金会委托，根据托管合同安全保管全国社会保障基金资产的<b>商业银行以及其他金融机构</b>」；而<b>2001年版</b>办法仅指「取得社保基金托管业务资格的商业银行」。目前社保基金境内托管人来自<b>5家银行</b>——工行、农行、中行、建行与交通银行。<br><b>准入门槛与选聘：</b>办法要求社保基金会发布选聘信息，成立含足够数量独立人士的专家评审委员会，参照政府采购管理制度评审，投票提出建议名单后由社保基金会集体讨论决定并公布结果。托管人须具备专业托管能力与足够专职人员、<b>实缴资本不少于80亿元</b>、近<b>5年</b>无重大违法违规与重大行政处罚、具备完善治理与风控、安全高效清算交割能力及良好信息技术服务能力。南开大学金融发展研究院院长田利辉认为，这标志着社保基金托管体系从「银行主导」向「多元竞争」转型，是资本市场基础设施完善与长期资金入市机制深化的重要一环。<br><b>潜在入围方：</b>田利辉判断候选集中在两类——资本实力雄厚的股份制银行（招商银行、中信银行等），以及已有公募或企业年金托管经验的头部券商（中金公司、中信证券等）；某券商资深托管人士补充，建信信托、华润信托等头部信托在实体项目托管、非标资产保管上具备差异化优势，但信托业实缴资本达80亿元且托管经验达标者有限，属「有限度、高门槛的择优扩容」而非普惠放开。<b>2025年券商新增托管公募占比已升至15.56%</b>。受访人士认为，多元托管格局有助于分散单一机构操作风险，与社保基金新增股指期货、REITs等投资工具形成协同，但<b>托管人扩容本身不直接带来增量资金</b>。<br><b>口径提示：</b>办法<b>发布于12月7日</b>、落款11月27日，本卡 date-tag 取<b>12月17日原创解读报道日</b>，不把施行日或发布日写成报道日；「其他金融机构」是<b>准入范围表述</b>，不等于券商、信托已取得社保基金托管资格；80亿元是<b>实缴资本门槛</b>，不是管理规模或托管规模；5家银行是<b>当前</b>境内托管人，不是永久名单；15.56%为2025年券商新增托管公募占比，与社保基金托管份额不是同一口径；田利辉等表述属专家与业内观点，不构成投资建议。<br><b>对腾安启示：</b>托管资格扩容是长期资金入市的基础设施变化，不是销售端即刻可宣发的产品红利；对客材料不得预告「券商／信托即将托管社保基金」或据此推导增量资金与行情；涉及社保基金、养老金的产品说明须把「托管人」「投资管理人」「基金管理人」三个角色分清，避免把托管资质当作业绩背书；后续如出现正式选聘结果，再评估对机构业务合作与代销产品托底安排的影响。
        </div>
        <div class="card-footer">
          <a href="https://www.cs.com.cn/qs/2026/12/17/detail_2026121710059861.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">中国证券报·证券时报·12-17</span></a>
          <a href="https://www.nbd.com.cn/articles/2026-12-17/4680485.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">每日经济新闻·券商基金早参·12-17</span></a>
          <span class="impact-tag medium">影响：中</span>
        </div>
      </div>
'''
CARD3 = '''      <!-- S0 Card 3 (12-17 P2) -->
      <div class="card p2">
        <div class="card-top">
          <div class="card-title">🔵 年底再迎分红热潮·12月以来403只分红168.74亿元</div>
          <div class="card-meta">
            <span class="priority-tag normal">P2 建议了解</span>
            <span class="date-tag">12-17</span>
          </div>
        </div>
        <div class="card-body">
新华财经／中国证券报<b>2026年12月17日</b>刊发《年底再迎分红热潮 公募基金收益分配呈结构性分化》。<br><b>年末节奏：</b><b>截至12月16日</b>，12月以来公募基金合计分红<b>168.74亿元</b>、涉及<b>403只基金</b>（不同份额分别统计），与2025年同期基本持平，较11月同期增长约<b>2.5倍</b>，也超过11月整月分红规模。债券型基金是分红主力、占比<b>超七成</b>；其中中长期纯债型基金以<b>88.10亿元</b>居各类首位、占分红规模<b>52.21%</b>，近200只产品参与，上银慧嘉利分红<b>6.17亿元</b>为该类别唯一超5亿元产品，另有21只中长期纯债型基金分红超1亿元，超90只定开类债基参与分红。<br><b>结构分化：</b>权益类分红绝大部分由ETF实现，上证50ETF华夏以<b>13.01亿元</b>居首、是12月以来唯一分红超10亿元的产品；普通股票型、偏股混合型基金本月暂无分红记录。<b>23只</b>REITs合计分红<b>15.36亿元</b>，底层资产覆盖高速、科技数据中心、仓储物流等。全年来看，<b>截至12月16日</b>公募累计分红<b>超1700亿元</b>、涉及<b>超2800只基金</b>，总量同比回落；债券类合计分红超1000亿元、占比超六成但较去年同期下降超九个百分点，REITs全年分红<b>141.96亿元</b>、同比增<b>44.36%</b>，灵活配置型与偏股混合型分别分红82.93亿元、74.62亿元。近半数产品今年多次分红，<b>48只</b>产品分红次数均为<b>12次</b>；<b>134家</b>机构旗下产品分红，易方达以179.95亿元居首，华泰柏瑞122.01亿元、南方90.66亿元分列二三位。<br><b>口径提示：</b>168.74亿元／403只是<b>12月1日至16日</b>的发生额，超1700亿元／超2800只是<b>2026年初至12月16日</b>的年内累计，两者不可相加或相除；「不同份额分别统计」意味着只数不等于独立基金只数；分红本质是<b>把基金资产相应部分分配给持有人</b>，不额外增加投资收益，也不是净值涨幅或收益率；52.21%是中长期纯债型在12月分红额中的占比，与全年债券类「超六成」不是同一口径；天相投顾基金评价中心观点属机构分析，不构成投资建议。<br><b>对腾安启示：</b>对客分红展示须区分「本次分红金额／每份分红」「年内累计分红」与「基金收益率」，并标明份额类别与除息日；不得以分红次数或金额做业绩排名、不得把「按月分红」写成收益承诺或保本安排；现金分红与红利再投的默认选项、到账时点与税收提示须逐只核对，分红公告未落地前不做预约或营销预告。
        </div>
        <div class="card-footer">
          <a href="https://www.cnfin.com/gs-lb/detail/20261217/4510191_1.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华财经·中国证券报·12-17</span></a>
          <span class="impact-tag medium">影响：中</span>
        </div>
      </div>
'''
CARD4 = '''      <!-- S0 Card 4 (12-17 P2) -->
      <div class="card p2">
        <div class="card-top">
          <div class="card-title">🔵 募集期先延长后缩短·新基金择时费心思</div>
          <div class="card-meta">
            <span class="priority-tag normal">P2 建议了解</span>
            <span class="date-tag">12-17</span>
          </div>
        </div>
        <div class="card-body">
证券时报<b>2026年12月17日01:58</b>刊发（新浪财经转载东方财富网稿），证券时报记者梳理公告。<br><b>先延长：</b>临近年末，多只正在发行的新基金变更募集期限。招商基金旗下招商安驰混合基金于<b>12月1日</b>起募集、原定截止<b>12月11日</b>，现延长至<b>12月18日</b>；大成元腾优利债券基金原定截止2026年12月11日，延长至<b>12月30日</b>；财通资管中证红利增长ETF募集截止日由原定12月16日延长至<b>12月18日</b>。报道指出，在市场前景不明朗时部分产品新增销售周期长达<b>两个月</b>，用以预留灵活入市窗口。<br><b>再提前：</b>进入12月多项稳市场利好政策落地、市场预期改善后，不少延期产品随即提前结募。汇添富稳健多策略基金曾<b>三次</b>变更募集截止日：11月6日从11月10日延长至11月20日，11月19日再顺延至12月18日，<b>12月9日</b>第三次修改并提前结束募集。富国软件ETF此前公告募集期延长至<b>2027年1月29日</b>，后宣布自<b>2026年12月15日</b>起不再接受认购申请；泰康科技精选混合此前延长至12月28日，又在<b>12月16日</b>公告提前结束募集。<br><b>行业逻辑：</b>业内人士表示，延长募集期已成为公募新产品的择时打法：风险偏好偏弱时赋予产品后发建仓优势，确定性提升时快速收官、抓紧布局；结募时点直接关系新基金建仓成本，对后续业绩稳定性影响较大。<br><b>口径提示：</b>上述均为<b>管理人公告的募集期变更</b>，不是新基金获批、成立或发行规模数据；延长后截止日仍可能再变更，不得当作确定的成立日或打开申赎日；「12月多项稳市场利好政策落地」为报道对市场环境的描述，不是对具体政策的合规认定；提前结募不等于末日比例配售或募集规模上限已触及；两个月的销售周期是报道对部分产品的概括，不是行业统一安排；文中「业内人士」表述属观点，不构成投资建议。<br><b>对腾安启示：</b>代销排期须建立募集期变更的实时同步机制，对「已公告延长→又提前结募」的产品同步更新认购截止日、扣款与撤单规则、末日配售提示，避免按旧日历继续收款或错失尾盘；页面不得展示未生效的结募日，也不得把「提前结募」包装成额度稀缺或热销信号；对客说明要讲清结募时点影响的是建仓成本，不是未来收益保证。
        </div>
        <div class="card-footer">
          <a href="https://finance.sina.com.cn/roll/2026-12-17/doc-inkekhnh1136332.shtml" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新浪财经·证券时报·12-17</span></a>
          <span class="impact-tag medium">影响：中</span>
        </div>
      </div>
'''
S0_C1 = '      <!-- S0 Card 1 (12-16 P0) -->'
S0_GRID_END = '    </div>\n\n  </div>\n\n\n\n<!-- ============ Section 1: 重磅信息 ============ -->'

def s0_replace(x):
    assert x.count(S0_C1) == 1 and x.count(S0_GRID_END) == 1
    i, j = x.find(S0_C1), x.find(S0_GRID_END)
    assert i < j
    old = x[i:j]
    assert old.count('<div class="card p') == 4
    assert old.count('action-box') == 1
    new = CARD1 + CARD2 + CARD3 + CARD4
    assert new.count('<div class="card p') == 4
    assert new.count('action-box') == 0
    return x[:i] + new + x[j:]
step('s0', s0_replace, exp=(-3, -3))

# ============ 3. S2 换出 12-02 出窗卡，换入中基协行业形势分析座谈会 (12-16) ============
S2_OLD_C = '<!-- S2 Card: 基金销售适当性风险强匹配落地 中泰12月7日上线 (12-02 P1) -->'
S2_NEXT_C = '<!-- S2 Card: 主题投资风格管理指引12月1日施行 基金公司建风格库 (12-05 P1) -->'
S2_NEW = '''<!-- S2 Card: 中基协召开行业形势分析系列座谈会 (12-16 P1) -->
      <div class="card p1">
        <div class="card-top">
          <div class="card-title">🟡 中基协召开行业形势分析系列座谈会·明确2027年改革主线</div>
          <div class="card-meta">
            <span class="priority-tag important">P1 重要关注</span>
            <span class="date-tag">12-16</span>
          </div>
        </div>
        <div class="card-body">
中国证券投资基金业协会官网<b>2026年12月16日</b>发布《中国证券投资基金业协会召开行业形势分析系列座谈会》。<br><b>会议与参与方：</b>协会近日在<b>北京、上海</b>召开多场行业形势分析座谈会，传达学习中央政治局会议、中央经济工作会议、国务院常务会议、全国金融系统工作会议精神和证监会贯彻落实部署安排，分别与<b>公募基金公司、证券公司、私募基金管理人、行业智库、学术专家</b>等深入交流，分析当前宏观经济背景下资本市场和基金行业发展形势，听取对<b>2027年推进一流投资机构、一流行业协会建设</b>的意见建议。<br><b>形势判断：</b>与会代表认为2026年基金行业总体回升向好、结构向优向新：<b>国办54号文</b>对私募基金规范发展作出顶层设计，公募基金向投资者回报驱动深刻转型，私募证券产品丰富居民资产配置策略，私募股权基金尤其是创投基金「投早、投小、投长期、投硬科技」表现活跃。展望2027年机遇大于挑战，要在完善稳市机制、壮大中长期投资力量、防范输入性风险、强化全链条监管基础上，纵深推进资本市场投融资综合改革。专家同时提出要认真研判人工智能产业端与金融端的风险与机遇，优化估值与风控体系，发展多资产多策略资产配置，注重投后治理与赋能。<br><b>协会表态：</b>协会主要负责同志表示，基金行业要按照证监会统一部署，坚持<b>以防风险、强监管、促高质量发展为主线</b>，全面落实私募基金发展54号文和三年行动方案，<b>深入推进公募基金改革</b>，更好发挥基金在服务国家发展战略、服务投资者方面的职能作用，加快推进一流投资机构和一流行业协会建设。<br><b>口径提示：</b>本条是<b>协会座谈会新闻与方向性部署</b>，不是新发布的自律规则、征求意见稿或监管处罚；「近日」未披露具体召开日，页面按官网挂网日<b>12-16</b>标注；「2027年机遇大于挑战」是与会代表判断，不是监管预测或业绩指引；54号文与三年行动方案为既有文件，本卡不新增其条款解读；「两个一流」是建设目标，不构成对基金管理人、销售机构的即时合规义务或评级结论。<br><b>对腾安启示：</b>把「防风险、强监管、促高质量发展」作为明年产品与销售合规工作的主线，提前梳理多资产多策略配置、AI相关估值与风控口径以及投后陪伴材料；在此之前不得把座谈会表述写成已生效规则、产品准入或监管背书，也不得据「机遇大于挑战」做收益预期或对客营销承诺；引用行业判断须注明来源为协会座谈会与会代表观点。
        </div>
        <div class="card-footer">
          <a href="https://www.amac.org.cn/xwfb/xhyw/202612/t20261216_28291.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">中国基金业协会·12-16</span></a>
          <span class="impact-tag medium">影响：中</span>
        </div>
      </div>'''

def s2_replace(x):
    assert x.count(S2_OLD_C) == 1 and x.count(S2_NEXT_C) == 1
    i, j = x.find(S2_OLD_C), x.find(S2_NEXT_C)
    assert i < j
    k = x.find('<div class="card p1">', i)
    e = card_end(x, k) + len('</div>')
    assert e < j
    old = x[i:e]
    assert old.count('<div class="card p') == 1
    assert dv(old) == dv(S2_NEW), (dv(old), dv(S2_NEW))
    return x[:i] + S2_NEW + x[e:]
step('s2', s2_replace)

# ============ 4. S4 删与 S0 卡1 撞题的 T类份额切换倒计时卡 ============
S4_DUP_C = '                        <!-- S4 Card: 基金投顾T类份额切换进入倒计时 2200只增设 (12-14 P1) -->'
S5_M = '<!-- ============ Section 5: 金融科技与AI ============ -->'

def s4_drop(x):
    assert x.count(S4_DUP_C) == 1
    i = x.find(S4_DUP_C)
    k = x.find('<div class="card p1">', i)
    assert k > i
    e = card_end(x, k) + len('</div>')
    assert e < x.find(S5_M)
    old = x[i:e]
    assert old.count('<div class="card p') == 1
    assert dv(old) == (6, 6), dv(old)
    return x[:i] + x[e + 1:]   # 连尾部换行一并删除
step('s4', s4_drop, exp=(-6, -6))

# ============ 5. S6 行情（统一 12-16 收盘，腾讯行情兜底链同源） ============
M6 = '<!-- ============ Section 6: 市场行情速览 ============ -->'
M7 = '<!-- ============ Section 7: 关键时间线 ============ -->'

def s6_replace(x):
    assert x.count(M6) == 1 and x.count(M7) == 1
    i, j = x.find(M6), x.find(M7)
    seg = x[i:j]
    assert dv(seg) == (13, 13), dv(seg)
    seg = R(seg, '<div class="card-title">📈 A股、港股、美股12-15收盘·沪指3627.56跌0.14%｜美股三大指数全线下挫</div>',
            '<div class="card-title">📈 A股、港股、美股12-16收盘·沪指3622.14跌0.15%｜美股三大指数显著反弹</div>', 's6 title')
    seg = R(seg, '<span class="date-tag">12-15</span>', '<span class="date-tag">12-16</span>', 's6 date')
    old_a = '''              <b>A股（12-15收盘）</b><br>
              上证指数 <b>3627.56</b> <span style="color:#059669;">-0.14%</span>（-5.03点）<br>
              深证成指 <b>10771.87</b> <span style="color:#dc2626;">+0.21%</span>（+22.99点）<br>
              创业板指 <b>2329.16</b> <span style="color:#dc2626;">+0.28%</span>（+6.52点）<br>
              科创综指 <b>1534.66</b> <span style="color:#dc2626;">+0.67%</span>（+10.22点）<br>
              沪深两市全天成交 <b>13515亿元</b>、较上一交易日缩量 <b>1380亿元</b><br>
              人形机器人、固态电池与芯片产业链走强，超2100只个股上涨，华为算力与旅游酒店回调'''
    new_a = '''              <b>A股（12-16收盘）</b><br>
              上证指数 <b>3622.14</b> <span style="color:#059669;">-0.15%</span>（-5.42点）<br>
              深证成指 <b>10806.19</b> <span style="color:#dc2626;">+0.32%</span>（+34.32点）<br>
              创业板指 <b>2359.21</b> <span style="color:#dc2626;">+1.29%</span>（+30.05点）<br>
              科创综指 <b>1536.26</b> <span style="color:#dc2626;">+0.10%</span>（+1.60点）<br>
              沪深两市全天成交 <b>14017亿元</b>、较上一交易日放量 <b>502亿元</b><br>
              CPO、人形机器人与固态电池走强，大消费领跌，超1500只个股上涨、超3900只下跌'''
    seg = R(seg, old_a, new_a, 's6 A股')
    old_h = '''              <b>港股与美股（12-15收盘）</b><br>
              恒生指数 <b>22126.36</b> <span style="color:#059669;">-0.92%</span>（-206.01点）<br>
              恒生科技 <b>3596.52</b> <span style="color:#059669;">-1.00%</span>（-36.30点）<br>
              国企指数 <b>7535.62</b> <span style="color:#059669;">-0.69%</span>（-52.13点）<br>
              港股主板全日成交 <b>1658亿港元</b><br>
              道琼斯 <b>47713.51</b> <span style="color:#059669;">-1.62%</span>（-786.04点）<br>
              标普500 <b>6893.46</b> <span style="color:#059669;">-1.30%</span>（-91.12点）<br>
              纳斯达克 <b>23106.43</b> <span style="color:#059669;">-0.87%</span>（-202.32点）<br>
              标普500十一大板块全线下跌，能源与材料分别跌2.41%、2.21%领跌，房地产跌幅最小'''
    new_h = '''              <b>港股与美股（12-16收盘）</b><br>
              恒生指数 <b>21956.81</b> <span style="color:#059669;">-0.77%</span>（-169.55点）<br>
              恒生科技 <b>3556.93</b> <span style="color:#059669;">-1.10%</span>（-39.59点）<br>
              国企指数 <b>7487.92</b> <span style="color:#059669;">-0.63%</span>（-47.70点）<br>
              港股主板全日成交 <b>1675亿港元</b><br>
              道琼斯 <b>47916.42</b> <span style="color:#dc2626;">+0.43%</span>（+202.91点）<br>
              标普500 <b>6974.08</b> <span style="color:#dc2626;">+1.17%</span>（+80.62点）<br>
              纳斯达克 <b>23448.50</b> <span style="color:#dc2626;">+1.48%</span>（+342.07点）<br>
              标普500十一大板块八涨三跌，科技与通信服务分别涨2.53%、1.43%领涨'''
    seg = R(seg, old_h, new_h, 's6 港股美股')
    seg = R(seg, '腾讯自选股历史行情（2026-12-15收盘）', '腾讯自选股历史行情（2026-12-16收盘）', 's6 口径日期')
    seg = R(seg, '<span class="source-tag">腾讯自选股·统一行情·12-15</span>',
            '<span class="source-tag">腾讯自选股·统一行情·12-16</span>', 's6 源标签')
    old_links = '''          <a href="https://finance.sina.com.cn/jjxw/2026-12-15/doc-inkeezzq7413686.shtml" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新浪财经·新华财经·12-15</span></a>
          <a href="https://my-h5news.app.xinhuanet.com/h5/article.html?articleId=202612154e678339b57645aa9b609a0466a24a89" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华网·新华社·港股收盘·12-15</span></a>
          <a href="https://www.news.cn/fortune/20261216/ecc39ceaccec45a8b94a86766c274d0b/c.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华网·新华社·美股收盘·12-16</span></a>'''
    new_links = '''          <a href="https://www.cnfin.com/yw-lb/detail/20261216/4509833_1.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华财经·A股收评·12-16</span></a>
          <a href="https://paper.cnstock.com/html/2026-12/17/content_2303342.htm" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">上海证券报·A股板块·12-17</span></a>
          <a href="https://www.news.cn/fortune/20261216/2610d5a9064941cbb78239c63ab7c98a/c.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华网·新华社·港股收盘·12-16</span></a>
          <a href="https://www.news.cn/fortune/20261217/51384b91e4c64fad8a41d3d1a4b4ca63/c.html" target="_blank" style="color:#1890ff;text-decoration:none;"><span class="source-tag">新华网·新华社·美股收盘·12-17</span></a>'''
    seg = R(seg, old_links, new_links, 's6 links')
    assert dv(seg) == (13, 13), dv(seg)
    return x[:i] + seg + x[j:]
step('s6', s6_replace)

# ============ 6. S7 大事轴（8 条：增 2 删 2，整段重建） ============
def item(dot, ds, typ, url, title):
    return ('      <div class="timeline-item">\n'
            '        <div class="timeline-dot %s"></div>\n'
            '        <div class="timeline-date">%s</div>\n'
            '        <div class="timeline-title"><span class="timeline-type">%s</span>'
            '<a href="%s" target="_blank">%s</a></div>\n'
            '      </div>' % (dot, ds, typ, url, title))

ITEMS = [
    item('yellow', '2026-12-17', '公司',
         'https://data.eastmoney.com/notices/detail/588170/AN202612161832794449.html',
         '华夏基金副总经理郑煜退休离任'),
    item('green', '2026-12-17', '产品',
         'https://news.yunnan.cn/system/2026/12/17/034222712.shtml',
         '第二批个人养老金固收+基金登场'),
    item('green', '2026-12-16', '产品',
         'https://finance.sina.com.cn/stock/zqgd/2026-12-16/doc-inkehuku7019711.shtml',
         '航运ETF博时启动发行·赛道首发'),
    item('red', '2026-12-14', '监管',
         'https://www.csrc.gov.cn/csrc/c100028/c7677230/content.shtml',
         '证监会提出加快推动修改基金法'),
    item('green', '2026-12-14', '产品',
         'https://www.cs.com.cn/tzjj/etf/2026/12/14/detail_2026121410058855.html',
         '50余条指数修订今日实施'),
    item('yellow', '2026-12-14', '公司',
         'https://finance.eastmoney.com/a/202612143954477158.html',
         '交银施罗德袁庆伟任董事长'),
    item('red', '2026-12-09', '监管',
         'https://news.qq.com/rain/a/20261209A06DY100',
         '适当性细则适配收官·券商封堵刷测评'),
    item('blue', '2026-12-09', '行业',
         'https://www.cs.com.cn/tzjj/01/2026/12/09/detail_2026120910057638.html',
         '债券ETF规模重返万亿元'),
]
CONT = '<div style="background:white;border-radius:var(--radius);box-shadow:var(--shadow);padding:20px 24px;">'

def s7_replace(x):
    assert x.count(M7) == 1 and x.count(CONT) == 1
    c = x.find(CONT, x.find(M7))
    st = c + len(CONT) + 1
    assert x[st:].startswith('      <div class="timeline-item">')
    e = x.find('\n    </div>', st)
    assert e > st
    old = x[st:e]
    assert old.count('class="timeline-item"') == 8, old.count('class="timeline-item"')
    new = '\n'.join(ITEMS)
    assert new.count('class="timeline-item"') == 8
    assert dv(old) == dv(new) == (32, 32), (dv(old), dv(new))
    return x[:st] + new + x[e:]
step('s7', s7_replace)

# ============ 二阶段：全套断言 ============
print('\n===== PHASE 2 ASSERTIONS =====')
E = []
def ck(cond, msg):
    if not cond:
        E.append(msg)
        print('FAIL', msg)

ck(dv(s) == (212, 212), 'total div 212/212 (got %s)' % (dv(s),))
ck(s.count('</div>>') == 0, 'no stray </div>>')
ck('\ufffd' not in s, 'no U+FFFD')
ck('Section 8' not in s and 'S8' not in s, 'no S8')
ck(s.count('<div class="card-grid">') == orig.count('<div class="card-grid">'), 'card-grid count unchanged')
ck('\r' not in s, 'LF-only line endings preserved')

# meta
ck('<!-- daily-update: 2026-12-17 -->' in s, 'marker')
ck('📅 数据区间：2026.12.03 — 2026.12.17（每日更新）' in s, 'badge')
fp = re.search(r'<meta name="content-fingerprint" content="([^"]*)">', s).group(1)
desc = re.search(r'<meta name="description" content="([^"]*)">', s).group(1)
s0 = s[s.find('Section 0'):s.find('Section 1')]
titles = [re.sub(r'<[^>]+>', '', t) for t in re.findall(r'<div class="card-title[^>]*>(.*?)</div>', s0, re.S)]
fps = fp.split('|'); dsegs = desc.split('|')
ck(len(fps) == len(titles) == 4, 'fingerprint segments/cards = 4')
for seg in fps:
    ck(any(seg[:4] in t for t in titles), 'gate6 seg %s in S0 titles' % seg)
ck(len(dsegs) == 5, 'description 5 segments')
for seg in dsegs[:4]:
    ck(any(seg[:4] in t for t in titles), 'gate8 seg %s in S0 titles' % seg[:12])
ck('<span class="section-title">今日焦点</span>' in s0, 'S0 title 今日焦点')
ck('<span class="section-context">12月17日 · 4条今日要闻</span>' in s0, 'S0 context')
ck('.section-title-group' in s and '.section-context' in s[:s.find('Section 0')], 'title-group CSS intact')

# S0
ck(s0.count('<div class="card p') == 4, 'S0 4 cards (got %d)' % s0.count('<div class="card p'))
ck(s0.count('<!-- S0 Card') == 4, 'S0 4 comments')
dates = re.findall(r'date-tag">(\d{2})-(\d{2})<', s0)
ck(dates == [('12', '17')] * 4, 'S0 date-tags all 12-17 (%s)' % dates)
ck(s0.count('action-box') == 0, 'S0 no action-box (no P0 today)')
ck(s0.count('card p0') == 0, 'S0 no P0 card')
ck(s0.count('href="http') == 6, 'S0 source links = 2+2+1+1 = 6 (got %d)' % s0.count('href="http'))
ck(s0.count('class="card-footer"') == 4, 'S0 4 footers')
ck(s0.count('class="card-body"') == 4, 'S0 4 bodies')

# T-14 all date-tags
for m in re.finditer(r'<span class="date-tag">(\d{2})-(\d{2})</span>', s):
    dt = date(2026, int(m.group(1)), int(m.group(2)))
    ck(dt >= T14, 'date-tag %s >= T-14' % dt)
ck('12-02' not in s, 'out-of-window 12-02 fully gone')

# S1 / S3 / S5 与 CSS 逐字节未变；S4 仅删 1 卡
M1 = '<!-- ============ Section 1: 重磅信息 ============ -->'
M2 = '<!-- ============ Section 2: 监管政策 ============ -->'
M3 = '<!-- ============ Section 3:'
M4 = '<!-- ============ Section 4:'
ck(orig[orig.find(M1):orig.find(M2)] == s[s.find(M1):s.find(M2)], 'S1 byte-identical')
ck(orig[orig.find(M3):orig.find(M4)] == s[s.find(M3):s.find(M4)], 'S3 byte-identical')
old_s5 = orig[orig.find(S5_M):orig.find(M6)]
new_s5 = s[s.find(S5_M):s.find(M6)]
ck(old_s5 == new_s5, 'S5 byte-identical')
old_desc = re.search(r'<meta name="description" content="([^"]*)">', orig).group(1)
head_back = (s[:s.find('<!-- Stats Bar -->')]
             .replace('📅 数据区间：2026.12.03 — 2026.12.17（每日更新）', '📅 数据区间：2026.12.02 — 2026.12.16（每日更新）')
             .replace('<!-- daily-update: 2026-12-17 -->', '<!-- daily-update: 2026-12-16 -->')
             .replace('<meta name="description" content="%s">' % desc,
                      '<meta name="description" content="%s">' % old_desc)
             .replace('<meta name="content-fingerprint" content="公募基金|社保基金|年底再迎|募集期先">',
                      '<meta name="content-fingerprint" content="费率改革|个人养老|溢价风险|基构通上">'))
ck(orig[:orig.find('<!-- Stats Bar -->')] == head_back, 'head/CSS unchanged except intended meta')
ck(orig[orig.find(M4):orig.find(S5_M)].count('<div class="card p') -
   s[s.find(M4):s.find(S5_M)].count('<div class="card p') == 1, 'S4 exactly 1 card removed')

# S2
s2 = s[s.find(M2):s.find(M3)]
ck(s2.count('<div class="card p1">') == 4, 'S2 4 cards')
ck(s2.count('<!-- S2 Card') == 4, 'S2 4 comments')
ck('行业形势分析系列座谈会' in s2, 'S2 new AMAC card')
ck('amac.org.cn/xwfb/xhyw/202612/t20261216_28291.html' in s2, 'S2 AMAC link')

# S6
s6 = s[s.find(M6):s.find(M7)]
ck(dv(s6) == (13, 13), 'S6 div 13/13')
for v in ['3622.14', '10806.19', '2359.21', '1536.26', '21956.81', '3556.93', '7487.92',
          '47916.42', '6974.08', '23448.50', '14017亿元', '502亿元', '1675亿港元']:
    ck(v in s6, 'S6 has %s' % v)
ck(s6.count('数据源与口径：') == 1, 'S6 one 数据源与口径 line')
ck('腾讯自选股历史行情（2026-12-16收盘）' in s6, 'S6 口径日期')
for pat in ['不确定项说明', '历史冲突', '本期不列示', '逐项算式', 'iFind 口径说明', '用量已耗尽']:
    ck(pat not in s6, 'S6 no forbidden %s' % pat)
ck(s6.count('color:#dc2626;') == 6 and s6.count('color:#059669;') == 4,
   'S6 red/green counts (6/4) got %d/%d' % (s6.count('color:#dc2626;'), s6.count('color:#059669;')))

# S7
s7 = s[s.find(M7):]
items = re.findall(r'<div class="timeline-item">\s*<div class="timeline-dot ([^"]+)"></div>\s*'
                   r'<div class="timeline-date">([^<]+)</div>\s*'
                   r'<div class="timeline-title">(.*?)</div>\s*</div>', s7, re.S)
ck(s7.count('class="timeline-item"') == 8, 'S7 8 items')
ck(len(items) == 8, 'S7 8 well-formed items')
ds = [date.fromisoformat(x[1]) for x in items]
ck(ds == sorted(ds, reverse=True), 'S7 descending')
ck(all(d >= T14 for d in ds), 'S7 within T-14')
ck('timeline-desc' not in s7, 'S7 no timeline-desc')
dotmap = {'监管': 'red', '行业': 'blue', '公司': 'yellow', '产品': 'green'}
for dot, d, body in items:
    t = re.search(r'<span class="timeline-type">(监管|行业|公司|产品)</span>', body)
    a = re.search(r'<a href="https?://[^"]+" target="_blank">([^<]+)</a>', body)
    ck(bool(t) and bool(a), 'S7 item %s has type+link' % d)
    if t and a:
        ck(dot == dotmap[t.group(1)], 'S7 dot color %s for %s' % (dot, t.group(1)))
        ck(len(a.group(1)) <= 25, 'S7 title <=25 chars: %s' % a.group(1))
ck(dv(s7)[1] - dv(s7)[0] == 1, 'S7 tail slice bias same as baseline')

# 黑名单 / D 级外壳
BLACK = ['stcn', 'cls.cn', '21jingji.com', 'yicai.com', 'guba.eastmoney.com', 'toutiao', 'so.html5.qq.com']
for b in BLACK:
    ck(b not in s, 'no blacklist %s' % b)
for b in ['163.com/dy', 'weibo.com', 'k.sina.com.cn', 'dy.163.com', 'q.fund.sohu.com',
          'caifuhao.eastmoney.com', 'topnews.cn', 'futunn.com', 'jiantou8.com', 'cofool.com']:
    ck(b not in s, 'no D-shell %s' % b)

print('PHASE2 failures:', len(E))
if E:
    for e in E:
        print('  -', e)
    sys.exit(1)

data = s.encode('utf-8')
io.open(P, 'wb').write(data)
print('\nWROTE', P, len(data), 'bytes; div', dv(s))
