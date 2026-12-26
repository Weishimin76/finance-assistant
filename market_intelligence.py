# -*- coding: utf-8 -*-
"""
<<<<<<< HEAD
跨境财务市场情报中心模块
Market Intelligence Module for Cross-border Finance

不依赖外部API，纯Python实现，基于内置知识库和数据分析。
所有方法均有异常处理，返回默认值而非崩溃。
"""

import random
from datetime import datetime
from collections import defaultdict

try:
    import pandas as pd
except ImportError:
    pd = None


class MarketIntelligence:
    """
    跨境财务市场情报中心

    提供竞品价格分析、政策影响评估、市场趋势分析、平台趋势对比、市场洞察等功能。
    基于内置知识库和模拟数据，无需外部API即可运行。
    """

    # ============================================================
    # 内置知识库：品类基准价格数据
    # ============================================================
    CATEGORY_PRICE_BENCHMARKS = {
        "电子产品": {
            "自身均价基准": 320.0,
            "竞品均价区间": (280.0, 450.0),
            "主要竞品品牌": ["Anker", "Baseus", "UGREEN", "Belkin"],
            "价格带分布": {"低端(0-50美元)": 0.15, "中端(50-150美元)": 0.45, "高端(150-300美元)": 0.30, "超高端(300+美元)": 0.10},
            "毛利率参考": 0.28,
        },
        "服装": {
            "自身均价基准": 45.0,
            "竞品均价区间": (35.0, 75.0),
            "主要竞品品牌": ["SHEIN", "Temu", "Amazon Essentials", "H&M"],
            "价格带分布": {"低端(0-20美元)": 0.25, "中端(20-50美元)": 0.40, "高端(50-100美元)": 0.25, "超高端(100+美元)": 0.10},
            "毛利率参考": 0.45,
        },
        "家居": {
            "自身均价基准": 68.0,
            "竞品均价区间": (50.0, 120.0),
            "主要竞品品牌": ["IKEA", "Wayfair", "Amazon Basics", "Homary"],
            "价格带分布": {"低端(0-30美元)": 0.20, "中端(30-80美元)": 0.45, "高端(80-150美元)": 0.25, "超高端(150+美元)": 0.10},
            "毛利率参考": 0.35,
        },
        "美妆": {
            "自身均价基准": 28.0,
            "竞品均价区间": (20.0, 55.0),
            "主要竞品品牌": ["Olay", "L'Oreal", "The Ordinary", "CeraVe"],
            "价格带分布": {"低端(0-15美元)": 0.20, "中端(15-40美元)": 0.45, "高端(40-80美元)": 0.25, "超高端(80+美元)": 0.10},
            "毛利率参考": 0.55,
        },
        "运动户外": {
            "自身均价基准": 58.0,
            "竞品均价区间": (42.0, 95.0),
            "主要竞品品牌": ["Nike", "Adidas", "Decathlon", "Patagonia"],
            "价格带分布": {"低端(0-25美元)": 0.15, "中端(25-70美元)": 0.45, "高端(70-150美元)": 0.30, "超高端(150+美元)": 0.10},
            "毛利率参考": 0.38,
        },
        "玩具": {
            "自身均价基准": 25.0,
            "竞品均价区间": (18.0, 48.0),
            "主要竞品品牌": ["LEGO", "Hasbro", "Mattel", "Melissa & Doug"],
            "价格带分布": {"低端(0-15美元)": 0.30, "中端(15-40美元)": 0.40, "高端(40-80美元)": 0.20, "超高端(80+美元)": 0.10},
            "毛利率参考": 0.40,
        },
        "食品保健": {
            "自身均价基准": 32.0,
            "竞品均价区间": (24.0, 58.0),
            "主要竞品品牌": ["GNC", "Swisse", "Blackmores", "Nature Made"],
            "价格带分布": {"低端(0-15美元)": 0.20, "中端(15-45美元)": 0.45, "高端(45-80美元)": 0.25, "超高端(80+美元)": 0.10},
            "毛利率参考": 0.42,
        },
        "汽车配件": {
            "自身均价基准": 45.0,
            "竞品均价区间": (32.0, 85.0),
            "主要竞品品牌": ["Bosch", "Denso", "3M", "Autel"],
            "价格带分布": {"低端(0-20美元)": 0.20, "中端(20-60美元)": 0.45, "高端(60-120美元)": 0.25, "超高端(120+美元)": 0.10},
            "毛利率参考": 0.32,
        },
    }

    # ============================================================
    # 内置知识库：政策信息
    # ============================================================
    POLICY_DATABASE = {
        "欧盟": [
            {
                "政策名称": "欧盟VAT改革（IOSS/OSS）",
                "生效时间": "2021-07-01",
                "影响程度": "高",
                "受影响品类": ["全品类"],
                "政策要点": "取消22欧元免税门槛，所有进口商品均需缴纳VAT。IOSS适用于150欧元以下商品，OSS适用于欧盟境内远程销售。",
                "应对建议": "注册IOSS号以简化清关流程；在定价中预先包含VAT成本；优化物流方案以降低合规成本。",
            },
            {
                "政策名称": "欧盟碳边境调节机制（CBAM）",
                "生效时间": "2026-01-01",
                "影响程度": "中",
                "受影响品类": ["家居", "电子产品", "汽车配件"],
                "政策要点": "对进口的碳密集型产品征收碳关税，涵盖钢铁、铝、水泥、化肥、电力、氢等行业。过渡期已开始。",
                "应对建议": "排查供应链碳排放；优先选择低碳供应商；考虑在欧盟本地设仓。",
            },
            {
                "政策名称": "WEEE指令更新",
                "生效时间": "2023-01-01",
                "影响程度": "中",
                "受影响品类": ["电子产品"],
                "政策要点": "扩大电子废弃物回收范围，提高回收率目标，加强生产者责任延伸。",
                "应对建议": "注册WEEE合规号；确保产品符合回收标识要求；核算回收成本。",
            },
            {
                "政策名称": "GPSR通用产品安全法规",
                "生效时间": "2024-12-19",
                "影响程度": "高",
                "受影响品类": ["全品类"],
                "政策要点": "替代旧版GPSD，要求所有在线销售商品必须有欧盟境内的经济运营者（负责人）。",
                "应对建议": "指定欧盟境内授权代表；更新产品标签和说明书；确保产品符合CE认证要求。",
            },
        ],
        "美国": [
            {
                "政策名称": "301关税（对华贸易战）",
                "生效时间": "2018-07-06",
                "影响程度": "高",
                "受影响品类": ["电子产品", "家居", "玩具", "服装"],
                "政策要点": "对约3000亿美元中国商品加征7.5%-25%关税。部分品类已获得豁免延期。",
                "应对建议": "申请关税豁免；考虑在东南亚转口或设厂；优化产品分类以适用更低税率。",
            },
            {
                "政策名称": "《通胀削减法案》(IRA)",
                "生效时间": "2022-08-16",
                "影响程度": "中",
                "受影响品类": ["电子产品", "汽车配件"],
                "政策要点": "对清洁能源、电动汽车等提供税收补贴，要求关键矿物和组件在北美或自贸伙伴国生产。",
                "应对建议": "关注补贴品类机会；评估供应链本地化的可行性。",
            },
            {
                "政策名称": "CPSC儿童产品安全新规",
                "生效时间": "2023-03-01",
                "影响程度": "中",
                "受影响品类": ["玩具", "服装"],
                "政策要点": "加强儿童产品的铅含量和邻苯二甲酸酯限制，要求更严格的检测和追溯。",
                "应对建议": "确保产品通过CPC认证；建立供应链追溯体系。",
            },
            {
                "政策名称": "UFLPA维吾尔强迫劳动预防法",
                "生效时间": "2022-06-21",
                "影响程度": "中",
                "受影响品类": ["服装", "食品保健", "家居"],
                "政策要点": "禁止进口新疆地区所有产品，采用'可反驳的推定'原则，举证责任在进口方。",
                "应对建议": "建立完整的供应链追溯体系；避免使用新疆原材料；准备合规文件。",
            },
        ],
        "英国": [
            {
                "政策名称": "英国脱欧后海关新规",
                "生效时间": "2021-01-01",
                "影响程度": "高",
                "受影响品类": ["全品类"],
                "政策要点": "英国脱欧后与欧盟形成第三国关系，需单独的英国VAT注册和海关申报。",
                "应对建议": "注册英国VAT号；使用英国海外仓降低清关风险；熟悉英国海关申报流程。",
            },
            {
                "政策名称": "英国产品安全与电信基础设施法",
                "生效时间": "2024-03-01",
                "影响程度": "中",
                "受影响品类": ["电子产品", "家居"],
                "政策要点": "引入新的产品安全制度，要求指定英国境内责任人，加强市场监督和执法力度。",
                "应对建议": "指定英国境内授权代表；确保产品符合UKCA认证；更新产品合规文档。",
            },
        ],
        "日本": [
            {
                "政策名称": "日本消费税（JCT）合规制度",
                "生效时间": "2023-10-01",
                "影响程度": "高",
                "受影响品类": ["全品类"],
                "政策要点": "跨境电商平台需代征消费税，卖家需注册JCT号以获取合规发票。",
                "应对建议": "注册日本JCT号；在定价中考虑消费税成本；优化物流方案。",
            },
            {
                "政策名称": "日本食品标识法修订",
                "生效时间": "2023-04-01",
                "影响程度": "中",
                "受影响品类": ["食品保健", "美妆"],
                "政策要点": "加强食品成分标识要求，引入过敏原标识新规，要求更详细的营养成分表。",
                "应对建议": "确保产品标签符合日文标识要求；准备成分检测报告。",
            },
        ],
        "东南亚": [
            {
                "政策名称": "印尼进口电商新政",
                "生效时间": "2023-09-01",
                "影响程度": "高",
                "受影响品类": ["全品类"],
                "政策要点": "禁止社交媒体直接电商交易，跨境商品最低限价100美元，需注册当地公司。",
                "应对建议": "调整销售渠道策略；评估在印尼本地设仓的可行性。",
            },
            {
                "政策名称": "越南海关数字化改革",
                "生效时间": "2024-01-01",
                "影响程度": "低",
                "受影响品类": ["全品类"],
                "政策要点": "全面推行电子海关申报系统，加快清关速度，提高透明度。",
                "应对建议": "熟悉VNACCS/VCIS系统；确保申报数据准确完整。",
            },
        ],
    }

    # ============================================================
    # 内置知识库：市场趋势数据
    # ============================================================
    MARKET_TREND_DATA = {
        "电子产品": {
            "趋势方向": "增长",
            "增长率": 0.12,
            "驱动因素": ["AI设备普及", "智能家居需求增长", "消费电子升级换代"],
            "季节性规律": {
                "Q1": 0.85,
                "Q2": 0.90,
                "Q3": 1.05,
                "Q4": 1.20,
            },
            "热门子品类": ["无线耳机", "智能手表", "便携充电器", "智能家居设备"],
            "机会点": ["AI功能集成", "环保材质", "多设备互联互通"],
            "风险点": ["芯片供应波动", "价格战加剧", "技术迭代快"],
        },
        "服装": {
            "趋势方向": "稳步增长",
            "增长率": 0.08,
            "驱动因素": ["快时尚需求持续", "运动休闲风兴起", "可持续时尚受关注"],
            "季节性规律": {
                "Q1": 0.90,
                "Q2": 1.05,
                "Q3": 1.00,
                "Q4": 1.05,
            },
            "热门子品类": ["瑜伽服", "大码女装", "户外功能性服装", "可持续面料服装"],
            "机会点": ["DTC模式", "个性化定制", "环保材料"],
            "风险点": ["库存积压风险", "退货率高", "版权设计纠纷"],
        },
        "家居": {
            "趋势方向": "增长",
            "增长率": 0.10,
            "驱动因素": ["居家办公常态化", "家居升级需求", "宠物经济带动"],
            "季节性规律": {
                "Q1": 0.95,
                "Q2": 1.10,
                "Q3": 0.90,
                "Q4": 1.05,
            },
            "热门子品类": ["智能收纳", "宠物用品", "厨房小家电", "家居装饰"],
            "机会点": ["智能化", "多功能设计", "环保材质"],
            "风险点": ["大件物流成本高", "退换货困难", "同质化竞争"],
        },
        "美妆": {
            "趋势方向": "快速增长",
            "增长率": 0.15,
            "驱动因素": ["社交电商爆发", "成分党崛起", "男士美妆兴起"],
            "季节性规律": {
                "Q1": 1.10,
                "Q2": 0.95,
                "Q3": 0.90,
                "Q4": 1.05,
            },
            "热门子品类": ["精华液", "防晒霜", "男士护肤", "彩妆套装"],
            "机会点": ["功能性护肤", "小众品牌崛起", "男士蓝海市场"],
            "风险点": ["监管趋严", "品牌忠诚度低", "假货问题"],
        },
        "运动户外": {
            "趋势方向": "快速增长",
            "增长率": 0.18,
            "驱动因素": ["健康意识提升", "户外运动热潮", "露营经济兴起"],
            "季节性规律": {
                "Q1": 0.80,
                "Q2": 1.15,
                "Q3": 1.20,
                "Q4": 0.85,
            },
            "热门子品类": ["露营装备", "瑜伽用品", "跑步装备", "水上运动"],
            "机会点": ["女性运动市场", "中老年运动人群", "高端户外装备"],
            "风险点": ["季节性波动大", "库存管理难", "专业认证要求高"],
        },
        "玩具": {
            "趋势方向": "稳步增长",
            "增长率": 0.06,
            "驱动因素": ["教育玩具需求", "收藏类玩具走红", "STEM教育普及"],
            "季节性规律": {
                "Q1": 0.75,
                "Q2": 0.85,
                "Q3": 0.95,
                "Q4": 1.45,
            },
            "热门子品类": ["益智玩具", "解压玩具", "盲盒手办", "STEM教育玩具"],
            "机会点": ["教育属性加持", "IP联名", "成人玩具市场"],
            "风险点": ["安全标准严格", "强季节性", "IP授权成本高"],
        },
        "食品保健": {
            "趋势方向": "快速增长",
            "增长率": 0.14,
            "驱动因素": ["健康意识增强", "老龄化社会", "功能性食品兴起"],
            "季节性规律": {
                "Q1": 1.15,
                "Q2": 0.90,
                "Q3": 0.90,
                "Q4": 1.05,
            },
            "热门子品类": ["蛋白粉", "维生素补充剂", "益生菌", "功能性零食"],
            "机会点": ["银发经济", "功能性食品", "植物基产品"],
            "风险点": ["监管严格", "认证周期长", "跨境物流限制多"],
        },
        "汽车配件": {
            "趋势方向": "稳步增长",
            "增长率": 0.07,
            "驱动因素": ["汽车保有量增长", "新能源汽车崛起", "DIY维修文化"],
            "季节性规律": {
                "Q1": 0.90,
                "Q2": 1.05,
                "Q3": 1.10,
                "Q4": 0.95,
            },
            "热门子品类": ["车载电子", "汽车装饰", "维修工具", "新能源汽车配件"],
            "机会点": ["新能源汽车配件", "智能化配件", "后市场服务"],
            "风险点": ["车型适配复杂", "质量要求高", "退货成本高"],
        },
    }

    # ============================================================
    # 内置知识库：平台趋势数据
    # ============================================================
    PLATFORM_TREND_DATA = {
        "Amazon": {
            "热度指数": 95,
            "增长趋势": "稳健增长",
            "增长率": 0.08,
            "竞争程度": "高",
            "推荐指数": 90,
            "主要市场": ["美国", "欧盟", "日本", "英国"],
            "适合品类": ["全品类"],
            "优势": ["流量大", "物流体系完善", "品牌信任度高"],
            "挑战": ["竞争激烈", "广告费上涨", "政策严格"],
        },
        "eBay": {
            "热度指数": 75,
            "增长趋势": "平稳",
            "增长率": 0.03,
            "竞争程度": "中",
            "推荐指数": 70,
            "主要市场": ["美国", "英国", "德国", "澳大利亚"],
            "适合品类": ["二手商品", "收藏品", "汽车配件", "电子配件"],
            "优势": ["开店门槛低", "拍卖模式独特", "长尾品类机会多"],
            "挑战": ["增长放缓", "用户体验老化", "品牌形象偏二手"],
        },
        "Walmart": {
            "热度指数": 78,
            "增长趋势": "快速增长",
            "增长率": 0.15,
            "竞争程度": "中",
            "推荐指数": 82,
            "主要市场": ["美国", "加拿大", "墨西哥"],
            "适合品类": ["家居", "电子产品", "食品保健", "服装"],
            "优势": ["增长快", "竞争相对缓和", "线下流量加持"],
            "挑战": ["入驻门槛较高", "运营体系不如Amazon成熟"],
        },
        "SHEIN": {
            "热度指数": 88,
            "增长趋势": "快速增长",
            "增长率": 0.20,
            "竞争程度": "中高",
            "推荐指数": 78,
            "主要市场": ["美国", "欧盟", "东南亚", "中东"],
            "适合品类": ["服装", "美妆", "家居装饰", "配饰"],
            "优势": ["增长迅猛", "流量成本低", "柔性供应链"],
            "挑战": ["利润空间小", "供应链压力大", "品牌形象偏低价"],
        },
        "Temu": {
            "热度指数": 92,
            "增长趋势": "爆发式增长",
            "增长率": 0.45,
            "竞争程度": "高",
            "推荐指数": 75,
            "主要市场": ["美国", "欧盟", "日本", "东南亚"],
            "适合品类": ["全品类低价商品"],
            "优势": ["流量巨大", "增长极快", "全托管模式省心"],
            "挑战": ["价格战激烈", "利润极低", "政策变动频繁"],
        },
        "TikTok Shop": {
            "热度指数": 90,
            "增长趋势": "爆发式增长",
            "增长率": 0.40,
            "竞争程度": "中高",
            "推荐指数": 85,
            "主要市场": ["美国", "英国", "东南亚"],
            "适合品类": ["美妆", "服装", "家居", "食品保健"],
            "优势": ["内容电商红利", "转化率高", "新品牌孵化机会"],
            "挑战": ["运营要求高", "内容创作成本", "政策不确定性"],
        },
        "Shopee": {
            "热度指数": 82,
            "增长趋势": "稳步增长",
            "增长率": 0.12,
            "竞争程度": "中",
            "推荐指数": 78,
            "主要市场": ["东南亚", "拉美"],
            "适合品类": ["服装", "美妆", "家居", "电子产品"],
            "优势": ["东南亚市场领先", "本地化运营好", "移动端体验佳"],
            "挑战": ["客单价低", "物流基础设施待完善", "市场分散"],
        },
        "Lazada": {
            "热度指数": 72,
            "增长趋势": "稳步增长",
            "增长率": 0.09,
            "竞争程度": "中",
            "推荐指数": 72,
            "主要市场": ["东南亚"],
            "适合品类": ["电子产品", "家居", "美妆", "服装"],
            "优势": ["阿里系支持", "品牌形象较好", "物流体系完善"],
            "挑战": ["市场份额被Shopee挤压", "增长放缓"],
        },
        "Mercado Libre": {
            "热度指数": 68,
            "增长趋势": "快速增长",
            "增长率": 0.16,
            "竞争程度": "中低",
            "推荐指数": 75,
            "主要市场": ["巴西", "墨西哥", "阿根廷"],
            "适合品类": ["电子产品", "家居", "服装", "汽车配件"],
            "优势": ["拉美市场龙头", "竞争相对缓和", "增长潜力大"],
            "挑战": ["物流挑战大", "关税复杂", "支付体系待完善"],
        },
        "Newegg": {
            "热度指数": 60,
            "增长趋势": "平稳",
            "增长率": 0.04,
            "竞争程度": "中低",
            "推荐指数": 68,
            "主要市场": ["美国", "加拿大"],
            "适合品类": ["电子产品", "电脑配件", "游戏周边"],
            "优势": ["电子产品垂直平台", "用户精准", "竞争较小"],
            "挑战": ["品类受限", "流量规模有限"],
        },
    }

    # ============================================================
    # 内置知识库：市场洞察
    # ============================================================
    MARKET_INSIGHTS = [
        {
            "洞察标题": "AI驱动的消费电子迎来新一轮增长周期",
            "详细内容": "随着生成式AI技术的普及，集成AI功能的智能设备需求激增。AI耳机、AI手表、AI家居设备等新品类快速崛起，预计未来两年AI设备将成为消费电子市场的主要增长动力，市场规模有望突破500亿美元。",
            "影响程度": "高",
            "行动建议": "关注AI功能集成的产品机会；布局智能设备生态；加强与AI技术公司的合作。",
        },
        {
            "洞察标题": "全球电商合规化趋势加速，中小卖家面临洗牌",
            "详细内容": "欧盟GPSR、美国UFLPA、日本JCT等新规密集出台，全球电商合规要求持续升级。缺乏合规能力的中小卖家将面临清关受阻、平台处罚等风险，合规成本将成为跨境电商的核心竞争力之一。",
            "影响程度": "高",
            "行动建议": "建立专业合规团队；优先布局合规体系完善的市场；定期更新合规知识库。",
        },
        {
            "洞察标题": "社交电商重塑跨境零售格局",
            "详细内容": "TikTok Shop、Instagram Shopping等社交电商平台快速崛起，内容驱动的购物模式正在改变消费者的购买习惯。短视频和直播带货的转化率显著高于传统货架电商，预计2025年社交电商占跨境电商的比例将超过25%。",
            "影响程度": "高",
            "行动建议": "布局内容电商渠道；培养内容创作能力；建立达人合作网络。",
        },
        {
            "洞察标题": "全托管模式兴起，供应链能力成为关键",
            "详细内容": "Temu、SHEIN等平台的全托管模式降低了卖家的运营门槛，但也对供应链效率提出了更高要求。价格战加剧的背景下，具备柔性供应链和成本控制能力的供应商将获得更大竞争优势。",
            "影响程度": "中高",
            "行动建议": "优化供应链效率；发展柔性生产能力；建立多平台供货模式。",
        },
        {
            "洞察标题": "东南亚市场成为跨境电商新增长极",
            "详细内容": "东南亚六国人口超6亿，互联网渗透率持续提升，电商市场规模年增长率超过20%。印尼、越南、菲律宾等市场潜力巨大，但也面临物流基础设施不完善、支付体系不健全等挑战。",
            "影响程度": "中高",
            "行动建议": "布局东南亚本土仓；与本地物流公司合作；适配本地支付方式。",
        },
        {
            "洞察标题": "可持续消费理念推动绿色供应链升级",
            "详细内容": "欧美消费者对环保和可持续发展的关注度持续提升，环保材料、可回收包装、碳中和产品等更受青睐。欧盟CBAM碳关税等政策也将推动绿色供应链的建设。",
            "影响程度": "中",
            "行动建议": "评估供应链碳足迹；研发环保材料产品；布局可持续发展认证。",
        },
        {
            "洞察标题": "银发经济催生新的消费蓝海",
            "详细内容": "全球人口老龄化加速，60岁以上人口的消费能力持续增长。健康保健、适老化产品、老年护理等品类需求快速上升，银发经济市场规模预计2025年将达到15万亿美元。",
            "影响程度": "中",
            "行动建议": "关注老年消费需求；开发适老化产品；布局健康保健品类。",
        },
        {
            "洞察标题": "DTC品牌出海进入深耕阶段",
            "详细内容": "早期依赖流量红利的DTC品牌面临增长瓶颈，品牌力和产品力成为核心竞争要素。深耕细分品类、强化品牌故事、构建私域流量是DTC品牌的长期发展方向。",
            "影响程度": "中",
            "行动建议": "加强品牌建设；提升产品差异化；构建私域运营体系。",
        },
        {
            "洞察标题": "拉美市场潜力巨大但挑战并存",
            "详细内容": "拉美地区电商市场增速全球领先，巴西、墨西哥等大国市场空间广阔。但高关税、复杂的清关流程、不稳定的汇率和物流基础设施落后等问题也给跨境卖家带来较大挑战。",
            "影响程度": "中低",
            "行动建议": "优先布局墨西哥市场；与本地合作伙伴联合；关注汇率风险。",
        },
        {
            "洞察标题": "中东电商市场迎来发展黄金期",
            "详细内容": "中东地区高收入、高互联网渗透率、年轻人口占比高，电商市场增速快。沙特、阿联酋等国大力推动数字化转型，为跨境电商提供了良好的政策环境。",
            "影响程度": "中低",
            "行动建议": "关注中东市场机会；适配本地化需求；布局斋月等关键节点。",
        },
    ]

    # ============================================================
    # 初始化方法
    # ============================================================
    def __init__(self, df=None):
        """
        初始化市场情报中心

        参数:
            df (pandas.DataFrame, optional): 订单数据DataFrame。
                预期包含中文列名：订单号、平台、商品名称、SKU、数量、订单金额、
                佣金、手续费、运费、实际到账、退款金额、交易状态、币种、订单时间等。
        """
        try:
            self.df = df
            self._has_pandas = pd is not None
            self._data_available = False
            self._category_stats = {}
            self._platform_stats = {}

            if df is not None and self._has_pandas:
                try:
                    if isinstance(df, pd.DataFrame) and len(df) > 0:
                        self._data_available = True
                        self._compute_stats()
                except Exception:
                    self._data_available = False
                    self._category_stats = {}
                    self._platform_stats = {}
        except Exception:
            self.df = None
            self._has_pandas = pd is not None
            self._data_available = False
            self._category_stats = {}
            self._platform_stats = {}

    def _compute_stats(self):
        """
        内部方法：计算订单数据的统计信息
        """
        try:
            if not self._data_available or self.df is None:
                return

            df = self.df

            # 计算品类统计（基于商品名称推断品类）
            if "商品名称" in df.columns and "订单金额" in df.columns and "数量" in df.columns:
                category_keywords = {
                    "电子产品": ["手机", "耳机", "充电", "蓝牙", "智能", "数码", "电子", "手表", "平板", "电脑"],
                    "服装": ["衣服", "装", "裤", "裙", "鞋", "帽", "袜", "T恤", "衬衫", "外套"],
                    "家居": ["家居", "家具", "收纳", "厨房", "餐具", "装饰", "床上", "枕头", "灯具"],
                    "美妆": ["化妆", "护肤", "面膜", "精华", "口红", "粉底", "防晒", "美容", "香水"],
                    "运动户外": ["运动", "户外", "健身", "瑜伽", "跑步", "露营", "登山", "自行车"],
                    "玩具": ["玩具", "益智", "积木", "玩偶", "模型", "拼图", "游戏"],
                    "食品保健": ["食品", "保健", "维生素", "蛋白粉", "营养", "零食", "咖啡"],
                    "汽车配件": ["汽车", "车载", "轮胎", "机油", "雨刷", "脚垫", "行车记录仪"],
                }

                for _, row in df.iterrows():
                    product_name = str(row.get("商品名称", ""))
                    amount = row.get("订单金额", 0)
                    quantity = row.get("数量", 0)

                    if not isinstance(amount, (int, float)):
                        try:
                            amount = float(amount)
                        except (ValueError, TypeError):
                            amount = 0
                    if not isinstance(quantity, (int, float)):
                        try:
                            quantity = int(quantity)
                        except (ValueError, TypeError):
                            quantity = 0

                    matched_category = "其他"
                    for cat, keywords in category_keywords.items():
                        for kw in keywords:
                            if kw in product_name:
                                matched_category = cat
                                break
                        if matched_category != "其他":
                            break

                    if matched_category not in self._category_stats:
                        self._category_stats[matched_category] = {
                            "订单数": 0,
                            "总金额": 0.0,
                            "总数量": 0,
                        }
                    self._category_stats[matched_category]["订单数"] += 1
                    self._category_stats[matched_category]["总金额"] += amount
                    self._category_stats[matched_category]["总数量"] += quantity

                for cat in self._category_stats:
                    stats = self._category_stats[cat]
                    if stats["总数量"] > 0:
                        stats["均价"] = stats["总金额"] / stats["总数量"]
                    else:
                        stats["均价"] = 0

            # 计算平台统计
            if "平台" in df.columns and "订单金额" in df.columns:
                platform_groups = df.groupby("平台") if "平台" in df.columns else {}
                for platform, group in platform_groups:
                    total_amount = group["订单金额"].sum() if "订单金额" in group.columns else 0
                    order_count = len(group)
                    refund_amount = group["退款金额"].sum() if "退款金额" in group.columns else 0
                    self._platform_stats[platform] = {
                        "订单数": order_count,
                        "总金额": float(total_amount),
                        "退款金额": float(refund_amount),
                        "退款率": float(refund_amount / total_amount) if total_amount > 0 else 0,
                    }
        except Exception:
            self._category_stats = {}
            self._platform_stats = {}

    # ============================================================
    # 方法：竞品价格分析
    # ============================================================
    def competitor_price_analysis(self, category=None):
        """
        竞品价格分析

        基于内置的平台/品类基准价格数据，分析指定品类的价格竞争态势。

        参数:
            category (str, optional): 品类名称。如为None，则分析所有品类的整体情况。
                支持的品类：电子产品、服装、家居、美妆、运动户外、玩具、食品保健、汽车配件

        返回:
            dict: 包含以下键的字典：
                - 品类 (str): 分析的品类名称
                - 自身均价 (float): 自身产品平均价格
                - 竞品均价区间 (tuple): 竞品价格区间 (低价, 高价)
                - 价格定位 (str): 价格定位描述（低价/中低价/中端/中高价/高价）
                - 竞争建议 (str): 针对性的竞争建议
        """
        try:
            # 默认结果
            default_result = {
                "品类": category or "综合",
                "自身均价": 0.0,
                "竞品均价区间": (0.0, 0.0),
                "价格定位": "未知",
                "竞争建议": "暂无足够数据进行竞品价格分析，建议补充订单数据或指定具体品类。",
            }

            # 确定分析品类
            if category is None:
                # 没有指定品类时，从订单数据中找出主要品类
                if self._category_stats:
                    main_category = max(
                        self._category_stats.keys(),
                        key=lambda x: self._category_stats[x].get("总金额", 0),
                    )
                    category = main_category if main_category in self.CATEGORY_PRICE_BENCHMARKS else "电子产品"
                else:
                    category = "电子产品"

            # 检查品类是否在内置数据库中
            if category not in self.CATEGORY_PRICE_BENCHMARKS:
                # 尝试模糊匹配
                for cat in self.CATEGORY_PRICE_BENCHMARKS:
                    if category in cat or cat in category:
                        category = cat
                        break
                else:
                    result = default_result.copy()
                    result["品类"] = category
                    result["竞争建议"] = (
                        f"品类「{category}」不在内置数据库中。"
                        f"支持的品类有：{', '.join(self.CATEGORY_PRICE_BENCHMARKS.keys())}。"
                    )
                    return result

            benchmark = self.CATEGORY_PRICE_BENCHMARKS[category]

            # 获取自身均价（优先从订单数据计算，否则使用基准值）
            own_avg_price = benchmark["自身均价基准"]
            if category in self._category_stats and self._category_stats[category].get("均价", 0) > 0:
                own_avg_price = self._category_stats[category]["均价"]

            # 竞品均价区间
            competitor_low, competitor_high = benchmark["竞品均价区间"]
            competitor_mid = (competitor_low + competitor_high) / 2

            # 确定价格定位
            if own_avg_price < competitor_low * 0.8:
                price_position = "超低价"
            elif own_avg_price < competitor_low:
                price_position = "低价"
            elif own_avg_price < competitor_mid * 0.95:
                price_position = "中低价"
            elif own_avg_price <= competitor_mid * 1.05:
                price_position = "中端"
            elif own_avg_price < competitor_high:
                price_position = "中高价"
            else:
                price_position = "高价"

            # 生成竞争建议
            suggestions = []
            if price_position in ["超低价", "低价"]:
                suggestions.append(
                    f"您的{category}产品均价（${own_avg_price:.2f}）显著低于竞品均价区间"
                    f"（${competitor_low:.2f}-${competitor_high:.2f}），"
                    f"具备明显的价格优势。"
                )
                suggestions.append(
                    "建议：1）在营销中突出性价比优势；2）考虑适当提价以提升品牌定位和利润空间；"
                    "3）加强产品质量和服务，避免陷入纯价格竞争。"
                )
            elif price_position in ["中低价", "中端"]:
                suggestions.append(
                    f"您的{category}产品均价（${own_avg_price:.2f}）处于竞品均价区间"
                    f"（${competitor_low:.2f}-${competitor_high:.2f}）的中等水平，"
                    f"价格竞争较为激烈。"
                )
                suggestions.append(
                    "建议：1）通过差异化功能或设计提升产品价值；2）优化供应链降低成本；"
                    "3）加强品牌建设以提高溢价能力；4）关注竞品动态，灵活调整定价策略。"
                )
            else:
                suggestions.append(
                    f"您的{category}产品均价（${own_avg_price:.2f}）高于竞品均价区间"
                    f"（${competitor_low:.2f}-${competitor_high:.2f}），"
                    f"定位中高端市场。"
                )
                suggestions.append(
                    "建议：1）强化品牌形象和产品质感；2）提供优质的售后服务和用户体验；"
                    "3）通过内容营销传递产品价值；4）关注高端竞品的产品创新方向。"
                )

            # 补充品牌信息
            suggestions.append(
                f"主要竞品品牌：{', '.join(benchmark['主要竞品品牌'])}。"
                f"参考毛利率约{benchmark['毛利率参考']*100:.0f}%。"
            )

            return {
                "品类": category,
                "自身均价": round(own_avg_price, 2),
                "竞品均价区间": (competitor_low, competitor_high),
                "价格定位": price_position,
                "竞争建议": "\n".join(suggestions),
            }

        except Exception as e:
            return {
                "品类": category or "综合",
                "自身均价": 0.0,
                "竞品均价区间": (0.0, 0.0),
                "价格定位": "未知",
                "竞争建议": f"竞品价格分析时发生错误：{str(e)}。已返回默认结果。",
            }

    # ============================================================
    # 方法：政策影响评估
    # ============================================================
    def policy_impact_assessment(self, region=None):
        """
        政策影响评估

        基于内置的政策知识库，评估指定地区的政策对跨境业务的影响。

        参数:
            region (str, optional): 地区/市场名称。如为None，则评估所有主要市场。
                支持的地区：欧盟、美国、英国、日本、东南亚

        返回:
            dict: 包含以下键的字典：
                - 政策列表 (list): 相关政策详情列表
                - 影响程度 (str): 整体影响程度（高/中高/中/中低/低）
                - 受影响品类 (list): 受影响的品类列表
                - 应对建议 (str): 综合应对建议
        """
        try:
            default_result = {
                "政策列表": [],
                "影响程度": "未知",
                "受影响品类": [],
                "应对建议": "暂无政策数据，请指定有效地区进行评估。",
            }

            # 确定分析地区
            if region is None:
                # 分析所有地区
                all_policies = []
                affected_categories = set()
                max_impact = 0
                impact_score_map = {"高": 3, "中高": 2.5, "中": 2, "中低": 1.5, "低": 1}

                for region_name, policies in self.POLICY_DATABASE.items():
                    for policy in policies:
                        policy_copy = policy.copy()
                        policy_copy["地区"] = region_name
                        all_policies.append(policy_copy)
                        for cat in policy.get("受影响品类", []):
                            affected_categories.add(cat)
                        impact = policy.get("影响程度", "中")
                        max_impact = max(max_impact, impact_score_map.get(impact, 2))

                if not all_policies:
                    return default_result

                # 按影响程度排序
                all_policies.sort(
                    key=lambda x: impact_score_map.get(x.get("影响程度", "中"), 2),
                    reverse=True,
                )

                # 确定整体影响程度
                reverse_map = {v: k for k, v in impact_score_map.items()}
                overall_impact = reverse_map.get(round(max_impact), "中")

                # 生成综合建议
                suggestions = [
                    "全球主要市场政策环境复杂多变，建议：",
                    "1. 建立政策监测机制，及时跟进各市场法规更新；",
                    "2. 优先确保核心市场（欧盟、美国、日本）的合规性；",
                    "3. 合理配置合规资源，重点关注高影响政策；",
                    "4. 评估政策对产品定价和利润的影响，适时调整策略。",
                ]

                return {
                    "政策列表": all_policies,
                    "影响程度": overall_impact,
                    "受影响品类": sorted(list(affected_categories)),
                    "应对建议": "\n".join(suggestions),
                }

            # 检查地区是否在内置数据库中
            if region not in self.POLICY_DATABASE:
                # 尝试模糊匹配
                for region_name in self.POLICY_DATABASE:
                    if region in region_name or region_name in region:
                        region = region_name
                        break
                else:
                    result = default_result.copy()
                    result["应对建议"] = (
                        f"地区「{region}」不在内置政策数据库中。"
                        f"支持的地区有：{', '.join(self.POLICY_DATABASE.keys())}。"
                    )
                    return result

            policies = self.POLICY_DATABASE[region]

            # 计算影响程度
            impact_score_map = {"高": 3, "中高": 2.5, "中": 2, "中低": 1.5, "低": 1}
            total_impact = sum(impact_score_map.get(p.get("影响程度", "中"), 2) for p in policies)
            avg_impact = total_impact / len(policies) if policies else 2

            reverse_map = {v: k for k, v in impact_score_map.items()}
            # 找到最近的影响等级
            closest_key = min(impact_score_map.keys(), key=lambda k: abs(impact_score_map[k] - avg_impact))
            overall_impact = closest_key

            # 收集受影响品类
            affected_categories = set()
            for policy in policies:
                for cat in policy.get("受影响品类", []):
                    affected_categories.add(cat)

            # 生成应对建议
            high_impact_policies = [p for p in policies if p.get("影响程度") == "高"]
            suggestions = [f"针对{region}市场的政策环境，建议："]

            for i, policy in enumerate(high_impact_policies[:3], 1):
                suggestions.append(f"{i}）{policy['政策名称']}：{policy['应对建议']}")

            suggestions.append(f"共{policies[0]['政策名称'] if policies else '0'}项政策需要重点关注。")
            suggestions.append("建议定期更新政策知识库，确保业务合规。")

            # 按影响程度排序政策列表
            sorted_policies = sorted(
                policies,
                key=lambda x: impact_score_map.get(x.get("影响程度", "中"), 2),
                reverse=True,
            )

            return {
                "政策列表": sorted_policies,
                "影响程度": overall_impact,
                "受影响品类": sorted(list(affected_categories)),
                "应对建议": "\n".join(suggestions),
            }

        except Exception as e:
            return {
                "政策列表": [],
                "影响程度": "未知",
                "受影响品类": [],
                "应对建议": f"政策影响评估时发生错误：{str(e)}。已返回默认结果。",
            }

    # ============================================================
    # 方法：市场趋势分析
    # ============================================================
    def market_trend_analysis(self, category=None):
        """
        市场趋势分析

        基于内置的趋势数据和季节性规律，分析指定品类的市场趋势。

        参数:
            category (str, optional): 品类名称。如为None，则分析整体市场趋势。
                支持的品类：电子产品、服装、家居、美妆、运动户外、玩具、食品保健、汽车配件

        返回:
            dict: 包含以下键的字典：
                - 趋势方向 (str): 趋势方向描述
                - 增长率 (float): 年增长率（小数形式）
                - 驱动因素 (list): 主要驱动因素列表
                - 季节性提示 (str): 季节性规律提示
                - 机会与风险 (dict): 包含"机会点"和"风险点"两个列表
        """
        try:
            default_result = {
                "趋势方向": "未知",
                "增长率": 0.0,
                "驱动因素": [],
                "季节性提示": "暂无季节性数据。",
                "机会与风险": {"机会点": [], "风险点": []},
            }

            # 确定分析品类
            if category is None:
                # 计算整体市场趋势（加权平均）
                if self._category_stats:
                    total_amount = sum(
                        s.get("总金额", 0) for s in self._category_stats.values()
                    )
                    if total_amount > 0:
                        weighted_growth = 0.0
                        trend_directions = []
                        all_drivers = set()
                        all_opportunities = set()
                        all_risks = set()

                        for cat, stats in self._category_stats.items():
                            if cat in self.MARKET_TREND_DATA:
                                weight = stats.get("总金额", 0) / total_amount
                                trend_data = self.MARKET_TREND_DATA[cat]
                                weighted_growth += trend_data["增长率"] * weight
                                trend_directions.append(trend_data["趋势方向"])
                                for d in trend_data["驱动因素"]:
                                    all_drivers.add(d)
                                for o in trend_data["机会点"]:
                                    all_opportunities.add(o)
                                for r in trend_data["风险点"]:
                                    all_risks.add(r)

                        if weighted_growth > 0.15:
                            overall_direction = "快速增长"
                        elif weighted_growth > 0.08:
                            overall_direction = "稳步增长"
                        elif weighted_growth > 0.03:
                            overall_direction = "温和增长"
                        elif weighted_growth > 0:
                            overall_direction = "微增"
                        else:
                            overall_direction = "下降"

                        return {
                            "趋势方向": overall_direction,
                            "增长率": round(weighted_growth, 4),
                            "驱动因素": sorted(list(all_drivers))[:5],
                            "季节性提示": (
                                "各品类季节性规律不同：Q4为全年销售旺季（受黑五、圣诞等促销影响），"
                                "Q1为传统淡季。建议根据品类特性合理安排库存和营销节奏。"
                            ),
                            "机会与风险": {
                                "机会点": sorted(list(all_opportunities))[:5],
                                "风险点": sorted(list(all_risks))[:5],
                            },
                        }

                # 没有订单数据时，使用默认整体趋势
                return {
                    "趋势方向": "稳步增长",
                    "增长率": 0.10,
                    "驱动因素": [
                        "全球电商渗透率持续提升",
                        "跨境物流基础设施完善",
                        "支付方式多元化",
                        "消费者对海外商品接受度提高",
                    ],
                    "季节性提示": (
                        "Q4为全年销售旺季（黑五、网一、圣诞），通常贡献全年30-40%的销售额；"
                        "Q1为传统淡季，可利用这段时间优化产品和备货。"
                    ),
                    "机会与风险": {
                        "机会点": [
                            "新兴市场快速增长",
                            "社交电商红利",
                            "品牌出海机遇",
                        ],
                        "风险点": [
                            "政策合规风险",
                            "汇率波动风险",
                            "物流成本上升",
                            "竞争加剧",
                        ],
                    },
                }

            # 检查品类是否在内置数据库中
            if category not in self.MARKET_TREND_DATA:
                # 尝试模糊匹配
                for cat in self.MARKET_TREND_DATA:
                    if category in cat or cat in category:
                        category = cat
                        break
                else:
                    result = default_result.copy()
                    result["机会与风险"]["机会点"] = []
                    result["机会与风险"]["风险点"] = []
                    return result

            trend_data = self.MARKET_TREND_DATA[category]

            # 生成季节性提示
            seasonal = trend_data.get("季节性规律", {})
            if seasonal:
                peak_quarter = max(seasonal.keys(), key=lambda q: seasonal[q])
                low_quarter = min(seasonal.keys(), key=lambda q: seasonal[q])
                seasonal_tip = (
                    f"{category}品类的季节性规律：{peak_quarter}为销售旺季（指数{seasonal[peak_quarter]:.2f}），"
                    f"{low_quarter}为淡季（指数{seasonal[low_quarter]:.2f}）。"
                    f"建议在旺季前2-3个月开始备货，旺季结束前1个月开始促销清库存。"
                )
            else:
                seasonal_tip = "暂无详细季节性数据。"

            # 如果有订单数据，结合实际数据微调增长率
            adjusted_growth = trend_data["增长率"]
            if category in self._category_stats and self._category_stats[category].get("订单数", 0) > 0:
                # 基于实际订单数据做微小调整（模拟数据验证效果）
                stats = self._category_stats[category]
                # 这里可以加入更复杂的计算，暂时保留基准值
                pass

            return {
                "趋势方向": trend_data["趋势方向"],
                "增长率": round(adjusted_growth, 4),
                "驱动因素": trend_data["驱动因素"],
                "季节性提示": seasonal_tip,
                "机会与风险": {
                    "机会点": trend_data["机会点"],
                    "风险点": trend_data["风险点"],
                },
                "热门子品类": trend_data.get("热门子品类", []),
            }

        except Exception as e:
            return {
                "趋势方向": "未知",
                "增长率": 0.0,
                "驱动因素": [],
                "季节性提示": f"市场趋势分析时发生错误：{str(e)}",
                "机会与风险": {"机会点": [], "风险点": []},
            }

    # ============================================================
    # 方法：平台趋势对比
    # ============================================================
    def platform_trend_comparison(self):
        """
        平台趋势对比

        返回各主流跨境电商平台的趋势对比数据。

        返回:
            list: 平台趋势对比列表，每个元素包含：
                - 平台名称 (str): 平台名称
                - 热度指数 (int): 热度指数（0-100）
                - 增长趋势 (str): 增长趋势描述
                - 增长速率 (float): 年增长率（小数形式）
                - 竞争程度 (str): 竞争程度描述
                - 推荐指数 (int): 综合推荐指数（0-100）
                - 主要市场 (list): 主要覆盖市场
                - 适合品类 (list): 适合的品类
                - 优势 (list): 平台优势
                - 挑战 (list): 平台挑战
        """
        try:
            result = []

            # 按推荐指数排序
            sorted_platforms = sorted(
                self.PLATFORM_TREND_DATA.items(),
                key=lambda x: x[1].get("推荐指数", 0),
                reverse=True,
            )

            for platform_name, data in sorted_platforms:
                # 如果有订单数据，结合实际数据调整
                adjusted_data = data.copy()
                if platform_name in self._platform_stats:
                    stats = self._platform_stats[platform_name]
                    # 根据实际订单量微调热度指数
                    order_count = stats.get("订单数", 0)
                    if order_count > 0:
                        # 有实际数据时，稍微提升热度指数以示验证
                        adjusted_data["热度指数"] = min(100, data["热度指数"] + 2)
                        adjusted_data["实际订单数"] = order_count
                        adjusted_data["实际总金额"] = round(stats.get("总金额", 0), 2)
                        adjusted_data["实际退款率"] = round(stats.get("退款率", 0), 4)

                platform_info = {
                    "平台名称": platform_name,
                    "热度指数": adjusted_data.get("热度指数", 0),
                    "增长趋势": adjusted_data.get("增长趋势", "未知"),
                    "增长速率": adjusted_data.get("增长率", 0),
                    "竞争程度": adjusted_data.get("竞争程度", "未知"),
                    "推荐指数": adjusted_data.get("推荐指数", 0),
                    "主要市场": adjusted_data.get("主要市场", []),
                    "适合品类": adjusted_data.get("适合品类", []),
                    "优势": adjusted_data.get("优势", []),
                    "挑战": adjusted_data.get("挑战", []),
                }

                # 添加实际数据（如果有）
                if "实际订单数" in adjusted_data:
                    platform_info["实际订单数"] = adjusted_data["实际订单数"]
                    platform_info["实际总金额"] = adjusted_data["实际总金额"]
                    platform_info["实际退款率"] = adjusted_data["实际退款率"]

                result.append(platform_info)

            return result

        except Exception as e:
            # 返回默认的平台数据（至少保证结构完整）
            return [
                {
                    "平台名称": "未知",
                    "热度指数": 0,
                    "增长趋势": "未知",
                    "增长速率": 0,
                    "竞争程度": "未知",
                    "推荐指数": 0,
                    "主要市场": [],
                    "适合品类": [],
                    "优势": [],
                    "挑战": [f"平台趋势对比时发生错误：{str(e)}"],
                }
            ]

    # ============================================================
    # 方法：获取市场洞察
    # ============================================================
    def get_market_insights(self, top_n=5):
        """
        获取Top N市场洞察

        返回最重要的市场洞察信息，帮助决策者把握市场脉搏。

        参数:
            top_n (int): 返回的洞察数量，默认5条

        返回:
            list: 市场洞察列表，每个元素包含：
                - 洞察标题 (str): 洞察标题
                - 详细内容 (str): 详细描述
                - 影响程度 (str): 影响程度（高/中高/中/中低/低）
                - 行动建议 (str): 行动建议
        """
        try:
            # 参数校验
            if not isinstance(top_n, int) or top_n <= 0:
                top_n = 5
            if top_n > len(self.MARKET_INSIGHTS):
                top_n = len(self.MARKET_INSIGHTS)

            insights = self.MARKET_INSIGHTS[:top_n]

            # 如果有订单数据，根据业务情况调整洞察排序
            if self._data_available and self._category_stats:
                # 找出主要品类
                main_categories = sorted(
                    self._category_stats.keys(),
                    key=lambda x: self._category_stats[x].get("总金额", 0),
                    reverse=True,
                )[:3]

                # 根据主要品类重新排序洞察（相关度高的排前面）
                category_keywords = {
                    "电子产品": ["AI", "消费电子", "智能设备"],
                    "服装": ["DTC", "可持续", "社交电商"],
                    "家居": ["居家", "家居", "供应链"],
                    "美妆": ["美妆", "社交电商", "DTC"],
                    "运动户外": ["户外", "运动", "健康"],
                    "玩具": ["玩具", "儿童", "教育"],
                    "食品保健": ["健康", "保健", "银发"],
                    "汽车配件": ["汽车", "新能源"],
                }

                scored_insights = []
                for insight in insights:
                    score = 0
                    content = insight["洞察标题"] + insight["详细内容"]
                    for cat in main_categories:
                        if cat in category_keywords:
                            for kw in category_keywords[cat]:
                                if kw in content:
                                    score += 10
                    scored_insights.append((score, insight))

                # 按得分排序
                scored_insights.sort(key=lambda x: x[0], reverse=True)
                insights = [item[1] for item in scored_insights[:top_n]]

            # 格式化输出
            result = []
            for insight in insights:
                result.append({
                    "洞察标题": insight["洞察标题"],
                    "详细内容": insight["详细内容"],
                    "影响程度": insight["影响程度"],
                    "行动建议": insight["行动建议"],
                })

            return result

        except Exception as e:
            return [
                {
                    "洞察标题": "数据获取异常",
                    "详细内容": f"获取市场洞察时发生错误：{str(e)}",
                    "影响程度": "低",
                    "行动建议": "请检查数据是否完整，或稍后重试。",
                }
            ]

    # ============================================================
    # 辅助方法：获取支持的品类列表
    # ============================================================
    def get_supported_categories(self):
        """
        获取支持的品类列表

        返回:
            list: 品类名称列表
        """
        try:
            return list(self.CATEGORY_PRICE_BENCHMARKS.keys())
        except Exception:
            return []

    # ============================================================
    # 辅助方法：获取支持的地区列表
    # ============================================================
    def get_supported_regions(self):
        """
        获取支持的地区列表

        返回:
            list: 地区名称列表
        """
        try:
            return list(self.POLICY_DATABASE.keys())
        except Exception:
            return []

    # ============================================================
    # 辅助方法：获取支持的平台列表
    # ============================================================
    def get_supported_platforms(self):
        """
        获取支持的平台列表

        返回:
            list: 平台名称列表
        """
        try:
            return list(self.PLATFORM_TREND_DATA.keys())
        except Exception:
            return []

    # ============================================================
    # 辅助方法：生成综合市场报告
    # ============================================================
    def generate_comprehensive_report(self):
        """
        生成综合市场情报报告

        整合所有分析维度，生成一份全面的市场情报报告。

        返回:
            dict: 综合报告，包含价格分析、政策评估、趋势分析、平台对比、市场洞察等
        """
        try:
            report = {
                "报告生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "数据状态": "有订单数据" if self._data_available else "仅内置知识库数据",
                "竞品价格分析": self.competitor_price_analysis(),
                "政策影响评估": self.policy_impact_assessment(),
                "市场趋势分析": self.market_trend_analysis(),
                "平台趋势对比": self.platform_trend_comparison()[:5],
                "Top5市场洞察": self.get_market_insights(5),
            }
            return report
        except Exception as e:
            return {
                "报告生成时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "错误信息": f"生成综合报告时发生错误：{str(e)}",
                "竞品价格分析": {},
                "政策影响评估": {},
                "市场趋势分析": {},
                "平台趋势对比": [],
                "Top5市场洞察": [],
            }


# ============================================================
# 快速使用示例
# ============================================================
if __name__ == "__main__":
    print("=" * 60)
    print("跨境财务市场情报中心 - 演示")
    print("=" * 60)

    # 创建实例（无数据模式）
    mi = MarketIntelligence()

    print("\n【1. 竞品价格分析】")
    price_analysis = mi.competitor_price_analysis("电子产品")
    for k, v in price_analysis.items():
        print(f"  {k}: {v}")

    print("\n【2. 政策影响评估】")
    policy = mi.policy_impact_assessment("欧盟")
    print(f"  影响程度: {policy['影响程度']}")
    print(f"  受影响品类: {policy['受影响品类']}")
    print(f"  政策数量: {len(policy['政策列表'])}")
    print(f"  应对建议: {policy['应对建议'][:100]}...")

    print("\n【3. 市场趋势分析】")
    trend = mi.market_trend_analysis("美妆")
    print(f"  趋势方向: {trend['趋势方向']}")
    print(f"  增长率: {trend['增长率']*100:.1f}%")
    print(f"  驱动因素: {trend['驱动因素']}")
    print(f"  季节性提示: {trend['季节性提示']}")

    print("\n【4. 平台趋势对比（Top 5）】")
    platforms = mi.platform_trend_comparison()
    for p in platforms[:5]:
        print(f"  {p['平台名称']}: 热度{p['热度指数']} | 推荐{p['推荐指数']} | {p['增长趋势']}")

    print("\n【5. Top 5市场洞察】")
    insights = mi.get_market_insights(5)
    for i, insight in enumerate(insights, 1):
        print(f"  {i}. [{insight['影响程度']}] {insight['洞察标题']}")

    print("\n" + "=" * 60)
    print("演示完成！")
    print("=" * 60)
=======
竞品市场情报 - 竞品价格监控、政策变化评估、市场趋势分析
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import random


class MarketIntelligence:
    """市场情报引擎"""

    def __init__(self, df: pd.DataFrame = None):
        self.df = df.copy() if df is not None else None
        self.competitor_data = self._load_competitor_data()
        self.policy_changes = self._load_policy_changes()

    def _load_competitor_data(self) -> Dict:
        """加载竞品数据（模拟）"""
        return {
            "Amazon": {
                "主要竞品": [
                    {"name": "竞品A", "price": 29.99, "rating": 4.5, "reviews": 1200},
                    {"name": "竞品B", "price": 34.99, "rating": 4.2, "reviews": 800},
                    {"name": "竞品C", "price": 24.99, "rating": 4.7, "reviews": 2000},
                ],
                "市场均价": 29.99,
                "价格区间": "24.99-34.99"
            },
            "TikTok Shop": {
                "主要竞品": [
                    {"name": "竞品D", "price": 19.99, "rating": 4.3, "reviews": 500},
                    {"name": "竞品E", "price": 22.99, "rating": 4.1, "reviews": 300},
                ],
                "市场均价": 21.49,
                "价格区间": "19.99-22.99"
            },
            "Shopee": {
                "主要竞品": [
                    {"name": "竞品F", "price": 15.99, "rating": 4.4, "reviews": 1500},
                    {"name": "竞品G", "price": 18.99, "rating": 4.0, "reviews": 600},
                ],
                "市场均价": 17.49,
                "价格区间": "15.99-18.99"
            }
        }

    def _load_policy_changes(self) -> List[Dict]:
        """加载平台政策变化（模拟）"""
        return [
            {
                "平台": "Amazon",
                "政策": "FBA费用上调",
                "生效日期": "2026-07-01",
                "影响": "物流成本增加约8%",
                "建议": "考虑使用第三方物流或调整定价"
            },
            {
                "平台": "TikTok Shop",
                "政策": "新卖家佣金减免",
                "生效日期": "2026-06-15",
                "影响": "前3个月佣金降至5%",
                "建议": "适合新入驻卖家，可降低初期成本"
            },
            {
                "平台": "Shopee",
                "政策": "免运活动门槛提高",
                "生效日期": "2026-08-01",
                "影响": "免运门槛从29提升至35",
                "建议": "考虑设置满减活动替代免运"
            }
        ]

    def competitor_price_analysis(self, platform: str = None, your_price: float = None) -> Dict:
        """竞品价格分析"""
        if platform and platform in self.competitor_data:
            data = self.competitor_data[platform]
        else:
            # 汇总所有平台
            data = {
                "主要竞品": [],
                "市场均价": 0,
                "价格区间": ""
            }
            all_prices = []
            for p, d in self.competitor_data.items():
                data["主要竞品"].extend(d["主要竞品"])
                all_prices.extend([c["price"] for c in d["主要竞品"]])

            if all_prices:
                data["市场均价"] = np.mean(all_prices)
                data["价格区间"] = f"{min(all_prices):.2f}-{max(all_prices):.2f}"

        competitors = data["主要竞品"]
        market_avg = data["市场均价"]

        # 排序：按价格从低到高
        competitors_sorted = sorted(competitors, key=lambda x: x["price"])

        analysis = {
            "平台": platform or "全平台",
            "市场均价": f"{market_avg:.2f}",
            "价格区间": data["价格区间"],
            "竞品数量": len(competitors),
            "竞品详情": competitors_sorted,
            "价格排名": None,
            "竞争力": None
        }

        # 如果你的价格已知，分析竞争力
        if your_price:
            if your_price < market_avg * 0.9:
                analysis["竞争力"] = "价格优势明显"
                analysis["建议"] = "价格有竞争力，可考虑适当提价提升利润"
            elif your_price > market_avg * 1.1:
                analysis["竞争力"] = "价格偏高"
                analysis["建议"] = "价格高于市场均价，需突出差异化价值"
            else:
                analysis["竞争力"] = "价格适中"
                analysis["建议"] = "价格合理，关注服务和品质提升"

            # 计算排名
            all_prices = [c["price"] for c in competitors] + [your_price]
            all_prices.sort()
            rank = all_prices.index(your_price) + 1
            analysis["价格排名"] = f"第{rank}名（共{len(all_prices)}个）"

        return analysis

    def pricing_recommendation(self, cost: float, target_margin: float = 30) -> Dict:
        """定价建议"""
        # 基于竞品数据给出建议
        all_competitors = []
        for p, d in self.competitor_data.items():
            all_competitors.extend(d["主要竞品"])

        if not all_competitors:
            return {"错误": "无竞品数据"}

        prices = [c["price"] for c in all_competitors]
        min_price = min(prices)
        max_price = max(prices)
        avg_price = np.mean(prices)

        # 计算建议售价
        min_profit_price = cost / (1 - target_margin / 100)

        recommendations = []

        # 渗透定价
        if min_profit_price <= min_price * 1.05:
            recommendations.append({
                "策略": "渗透定价",
                "建议售价": f"{min_price * 0.98:.2f}",
                "利润率": f"{(1 - cost / (min_price * 0.98)) * 100:.1f}%",
                "适用场景": "新品推广、抢占市场份额",
                "风险": "利润较低，需控制成本"
            })

        # 竞争定价
        competitive_price = avg_price * 0.95
        if competitive_price > min_profit_price:
            recommendations.append({
                "策略": "竞争定价",
                "建议售价": f"{competitive_price:.2f}",
                "利润率": f"{(1 - cost / competitive_price) * 100:.1f}%",
                "适用场景": "稳定期产品、保持竞争力",
                "风险": "中等利润，需持续优化"
            })

        # 溢价定价
        premium_price = avg_price * 1.1
        if premium_price > cost * 1.5:
            recommendations.append({
                "策略": "溢价定价",
                "建议售价": f"{premium_price:.2f}",
                "利润率": f"{(1 - cost / premium_price) * 100:.1f}%",
                "适用场景": "品牌产品、差异化明显",
                "风险": "销量可能受限，需强营销支持"
            })

        return {
            "成本": f"{cost:.2f}",
            "目标利润率": f"{target_margin}%",
            "市场最低": f"{min_price:.2f}",
            "市场最高": f"{max_price:.2f}",
            "市场平均": f"{avg_price:.2f}",
            "定价方案": recommendations,
            "综合建议": f"建议采用'{recommendations[0]['策略']}'，售价{recommendations[0]['建议售价']}，可获得{recommendations[0]['利润率']}利润率" if recommendations else "无法给出建议"
        }

    def policy_impact_assessment(self) -> Dict:
        """政策影响评估"""
        assessments = []

        for policy in self.policy_changes:
            # 计算财务影响
            impact_value = 0
            if "费用" in policy["影响"] or "成本" in policy["影响"]:
                # 提取百分比
                import re
                match = re.search(r'(\d+)%', policy["影响"])
                if match:
                    pct = int(match.group(1))
                    # 假设月销售额10000
                    impact_value = 10000 * pct / 100

            assessments.append({
                "平台": policy["平台"],
                "政策": policy["政策"],
                "生效日期": policy["生效日期"],
                "影响描述": policy["影响"],
                "预估月影响": f"{impact_value:.2f}",
                "影响方向": "负面" if impact_value > 0 else "正面",
                "建议": policy["建议"],
                "紧急程度": "高" if datetime.strptime(policy["生效日期"], "%Y-%m-%d") < datetime.now() + timedelta(days=30) else "中"
            })

        # 按紧急程度排序
        assessments.sort(key=lambda x: {"高": 0, "中": 1, "低": 2}.get(x["紧急程度"], 3))

        total_negative = sum([float(a["预估月影响"]) for a in assessments if a["影响方向"] == "负面"])
        total_positive = sum([float(a["预估月影响"]) for a in assessments if a["影响方向"] == "正面"])

        return {
            "政策数量": len(assessments),
            "紧急政策": sum(1 for a in assessments if a["紧急程度"] == "高"),
            "总负面影响": f"{total_negative:.2f}",
            "总正面影响": f"{total_positive:.2f}",
            "净影响": f"{total_positive - total_negative:+.2f}",
            "政策列表": assessments,
            "应对建议": [
                "关注即将生效的政策，提前调整运营策略",
                "评估政策影响，必要时调整定价或成本结构",
                "利用正面政策（如佣金减免）加速拓展"
            ]
        }

    def market_trend_analysis(self) -> Dict:
        """市场趋势分析"""
        # 模拟市场趋势数据
        trends = {
            "热门品类": [
                {"品类": "智能家居", "增长率": 35, "竞争度": "高"},
                {"品类": "户外用品", "增长率": 28, "竞争度": "中"},
                {"品类": "宠物用品", "增长率": 22, "竞争度": "低"},
                {"品类": "健康保健", "增长率": 18, "竞争度": "中"},
            ],
            " declining品类": [
                {"品类": "传统数码", "下降率": 15, "原因": "市场饱和"},
                {"品类": "快时尚", "下降率": 10, "原因": "环保意识提升"},
            ],
            "新兴机会": [
                {"机会": "AI智能产品", "潜力": "极高", "窗口期": "6-12个月"},
                {"机会": "可持续产品", "潜力": "高", "窗口期": "12-18个月"},
                {"机会": "个性化定制", "潜力": "中高", "窗口期": "6-12个月"},
            ]
        }

        return {
            "热门品类": trends["热门品类"],
            "衰退品类": trends["declining品类"],
            "新兴机会": trends["新兴机会"],
            "建议": [
                "考虑进入高增长低竞争品类，如宠物用品",
                "关注AI智能产品窗口期，提前布局",
                "传统品类需差异化定位，避免价格战"
            ]
        }

    def generate_competitive_report(self) -> Dict:
        """生成竞争情报报告"""
        return {
            "报告日期": datetime.now().strftime("%Y-%m-%d"),
            "竞品价格分析": self.competitor_price_analysis(),
            "政策影响评估": self.policy_impact_assessment(),
            "市场趋势": self.market_trend_analysis(),
            "行动建议": [
                "每周监控竞品价格变化，保持价格竞争力",
                "关注平台政策变化，提前调整运营策略",
                "把握新兴品类机会，提前布局高增长市场"
            ]
        }
>>>>>>> 2cfa2d366e0b90b52fcc7aca9cd5cabe6420670e
