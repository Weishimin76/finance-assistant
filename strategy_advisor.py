# -*- coding: utf-8 -*-
"""
<<<<<<< HEAD
跨境财务AI策略顾问模块
基于规则和算法的策略建议生成器，不依赖外部API或LLM
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Optional, Any


class StrategyAdvisor:
    """
    跨境财务AI策略顾问

    数据列说明（中文）：
    订单号、平台、商品名称、SKU、数量、订单金额、佣金、手续费、运费、
    实际到账、退款金额、交易状态、币种、订单时间
    """

    # 必需的核心列
    REQUIRED_COLUMNS = [
        '订单号', '平台', '商品名称', 'SKU', '数量', '订单金额',
        '佣金', '手续费', '运费', '实际到账', '退款金额', '交易状态', '币种', '订单时间'
    ]

    # 数值型列
    NUMERIC_COLUMNS = [
        '数量', '订单金额', '佣金', '手续费', '运费', '实际到账', '退款金额'
    ]

    def __init__(self, df: Optional[pd.DataFrame] = None):
        """
        初始化策略顾问

        Args:
            df: 订单数据DataFrame，可为空
        """
        self.df = None
        self._is_valid = False
        self._platform_list = []
        self._sku_list = []

        try:
            if df is not None and isinstance(df, pd.DataFrame) and len(df) > 0:
                # 复制数据避免修改原始数据
                self.df = df.copy()

                # 尝试转换数值列
                for col in self.NUMERIC_COLUMNS:
                    if col in self.df.columns:
                        self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)

                # 尝试转换时间列
                if '订单时间' in self.df.columns:
                    self.df['订单时间'] = pd.to_datetime(self.df['订单时间'], errors='coerce')

                # 获取平台和SKU列表
                if '平台' in self.df.columns:
                    self._platform_list = sorted(
                        [str(p) for p in self.df['平台'].dropna().unique().tolist()]
                    )
                if 'SKU' in self.df.columns:
                    self._sku_list = sorted(
                        [str(s) for s in self.df['SKU'].dropna().unique().tolist()]
                    )

                # 判断数据是否有效（至少有核心的金额和平台列）
                core_cols = ['平台', '订单金额', '实际到账']
                self._is_valid = all(col in self.df.columns for col in core_cols) and len(self.df) > 0

        except Exception as e:
            print(f"[StrategyAdvisor] 初始化异常: {e}")
            self.df = None
            self._is_valid = False
            self._platform_list = []
            self._sku_list = []

    def _get_valid_data(self, status_filter: bool = True) -> pd.DataFrame:
        """
        获取有效数据（过滤掉退款/取消的订单）

        Args:
            status_filter: 是否过滤交易状态

        Returns:
            过滤后的DataFrame
        """
        try:
            if self.df is None or not self._is_valid:
                return pd.DataFrame()

            data = self.df.copy()

            if status_filter and '交易状态' in data.columns:
                # 只保留成功/已完成的订单
                success_status = ['已完成', '成功', '完成', '交易成功', '已发货', 'shipped', 'completed']
                mask = data['交易状态'].astype(str).str.lower().isin(
                    [s.lower() for s in success_status]
                )
                # 如果过滤后为空，则不过滤
                if mask.sum() > 0:
                    data = data[mask]

            return data

        except Exception as e:
            print(f"[StrategyAdvisor] 获取有效数据异常: {e}")
            return pd.DataFrame()

    def _calc_profit_rate(self, row_data: pd.DataFrame) -> float:
        """
        计算利润率

        Args:
            row_data: 数据行或DataFrame汇总

        Returns:
            利润率（百分比）
        """
        try:
            if '订单金额' not in row_data or '实际到账' not in row_data:
                return 0.0

            revenue = float(row_data['订单金额']) if '订单金额' in row_data else 0.0
            actual = float(row_data['实际到账']) if '实际到账' in row_data else 0.0

            if revenue <= 0:
                return 0.0

            profit = actual - (row_data.get('退款金额', 0) if isinstance(row_data, dict) else 0)
            return round((actual / revenue) * 100, 2)

        except Exception:
            return 0.0

    def profit_boost_strategies(self) -> List[Dict[str, Any]]:
        """
        生成利润提升方案列表

        Returns:
            方案列表，每个方案包含：
            {方案名称, 预期收益, 实施难度, 具体建议, 优先级}
        """
        strategies = []

        try:
            data = self._get_valid_data()

            # 数据为空时返回默认建议
            if data.empty:
                return self._default_profit_strategies()

            # ========== 维度1：定价优化 ==========
            try:
                pricing_strategy = self._pricing_optimization_strategy(data)
                if pricing_strategy:
                    strategies.append(pricing_strategy)
            except Exception as e:
                print(f"[StrategyAdvisor] 定价优化策略生成异常: {e}")

            # ========== 维度2：成本控制 ==========
            try:
                cost_strategies = self._cost_control_strategies(data)
                strategies.extend(cost_strategies)
            except Exception as e:
                print(f"[StrategyAdvisor] 成本控制策略生成异常: {e}")

            # ========== 维度3：平台选择优化 ==========
            try:
                platform_strategy = self._platform_selection_strategy(data)
                if platform_strategy:
                    strategies.append(platform_strategy)
            except Exception as e:
                print(f"[StrategyAdvisor] 平台选择策略生成异常: {e}")

            # ========== 维度4：品类优化 ==========
            try:
                category_strategy = self._category_optimization_strategy(data)
                if category_strategy:
                    strategies.append(category_strategy)
            except Exception as e:
                print(f"[StrategyAdvisor] 品类优化策略生成异常: {e}")

            # ========== 维度5：退款率优化 ==========
            try:
                refund_strategy = self._refund_reduction_strategy(data)
                if refund_strategy:
                    strategies.append(refund_strategy)
            except Exception as e:
                print(f"[StrategyAdvisor] 退款优化策略生成异常: {e}")

            # 按优先级排序
            strategies.sort(key=lambda x: x.get('优先级', 0), reverse=True)

        except Exception as e:
            print(f"[StrategyAdvisor] 利润提升策略生成异常: {e}")
            strategies = self._default_profit_strategies()

        return strategies if strategies else self._default_profit_strategies()

    def _default_profit_strategies(self) -> List[Dict[str, Any]]:
        """
        返回默认的利润提升建议（数据不足时）
        """
        return [
            {
                '方案名称': '完善数据基础',
                '预期收益': '数据驱动决策',
                '实施难度': '低',
                '具体建议': '建议完善订单数据，包含平台、金额、费用等核心字段，以便生成精准的策略建议。',
                '优先级': 95
            },
            {
                '方案名称': '定价优化基准分析',
                '预期收益': '5%-15%',
                '实施难度': '中',
                '具体建议': '基于市场竞品分析，对高销量商品进行5%-10%的价格上调测试，观察销量变化以确定最优价格点。',
                '优先级': 80
            },
            {
                '方案名称': '多平台布局策略',
                '预期收益': '10%-25%',
                '实施难度': '高',
                '具体建议': '在保持主力平台的同时，拓展1-2个新兴平台，分散风险并获取新流量。建议优先考虑佣金率较低的平台。',
                '优先级': 70
            },
            {
                '方案名称': '物流成本优化',
                '预期收益': '3%-8%',
                '实施难度': '中',
                '具体建议': '对比多家物流服务商报价，对高重量/大体积商品优化包装设计，争取更优的物流折扣。',
                '优先级': 60
            },
            {
                '方案名称': '爆款品类深耕',
                '预期收益': '15%-30%',
                '实施难度': '中',
                '具体建议': '聚焦TOP 20%高利润品类，加大推广投入，开发同系列衍生SKU，形成品类护城河。',
                '优先级': 75
            }
        ]

    def _pricing_optimization_strategy(self, data: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """定价优化策略"""
        try:
            if '订单金额' not in data.columns or 'SKU' not in data.columns:
                return None

            # 计算整体平均利润率
            revenue = data['订单金额'].sum()
            actual = data['实际到账'].sum() if '实际到账' in data.columns else revenue * 0.8
            profit_rate = (actual / revenue * 100) if revenue > 0 else 0

            # 分析各SKU价格分布
            sku_price_stats = data.groupby('SKU')['订单金额'].agg(['mean', 'std', 'count'])
            high_volume_skus = sku_price_stats[sku_price_stats['count'] >= 5].sort_values('count', ascending=False)

            suggestion_parts = []
            expected_benefit = '3%-12%'
            priority = 75

            if profit_rate < 30:
                suggestion_parts.append(
                    f"当前整体利润率约为{profit_rate:.1f}%，偏低。建议对销量TOP10的商品进行5%-8%的价格上调测试。"
                )
                expected_benefit = '5%-15%'
                priority = 85
            elif profit_rate < 50:
                suggestion_parts.append(
                    f"当前整体利润率约为{profit_rate:.1f}%，处于中等水平。建议针对高销量低利润SKU进行差异化定价。"
                )
                priority = 75
            else:
                suggestion_parts.append(
                    f"当前整体利润率约为{profit_rate:.1f}%，表现良好。可考虑通过小幅降价提升销量，扩大市场份额。"
                )
                expected_benefit = '销量提升10%-20%'
                priority = 65

            if len(high_volume_skus) >= 3:
                top_skus = high_volume_skus.head(3).index.tolist()
                suggestion_parts.append(f"重点关注高销量SKU：{', '.join(top_skus[:3])}。")

            # 价格弹性分析提示
            suggestion_parts.append(
                "建议采用A/B测试方式，对同一商品在不同时间段或不同站点测试不同价格，"
                "计算价格弹性系数，找到利润最大化的价格点。"
            )

            return {
                '方案名称': '定价优化策略',
                '预期收益': expected_benefit,
                '实施难度': '中',
                '具体建议': ' '.join(suggestion_parts),
                '优先级': priority
            }

        except Exception as e:
            print(f"[StrategyAdvisor] 定价优化策略异常: {e}")
            return None

    def _cost_control_strategies(self, data: pd.DataFrame) -> List[Dict[str, Any]]:
        """成本控制策略（佣金、手续费、运费三个维度）"""
        strategies = []

        try:
            revenue = data['订单金额'].sum() if '订单金额' in data.columns else 0
            if revenue <= 0:
                return strategies

            # ---- 佣金分析 ----
            if '佣金' in data.columns:
                commission_total = data['佣金'].sum()
                commission_rate = (commission_total / revenue * 100) if revenue > 0 else 0

                priority = 70
                difficulty = '中'
                suggestion = (
                    f"当前整体佣金率约为{commission_rate:.1f}%。"
                    "建议与平台协商更高等级的卖家权益，争取佣金折扣或返点政策。"
                )

                if commission_rate > 15:
                    priority = 85
                    suggestion = (
                        f"当前佣金率{commission_rate:.1f}%偏高，优化空间较大。"
                        "建议：1) 申请平台大卖家计划获取佣金减免；2) 将部分高佣金类目商品转移至低佣金平台；"
                        "3) 优化类目选择，避免高佣金类目。"
                    )
                elif commission_rate < 8:
                    priority = 50
                    difficulty = '低'
                    suggestion = f"当前佣金率{commission_rate:.1f}%处于较低水平，优化空间有限。"

                strategies.append({
                    '方案名称': '佣金成本优化',
                    '预期收益': f'降低佣金率{max(1, int(commission_rate * 0.1))}-{max(2, int(commission_rate * 0.2))}个百分点',
                    '实施难度': difficulty,
                    '具体建议': suggestion,
                    '优先级': priority
                })

            # ---- 手续费分析 ----
            if '手续费' in data.columns:
                fee_total = data['手续费'].sum()
                fee_rate = (fee_total / revenue * 100) if revenue > 0 else 0

                if fee_rate > 3:
                    strategies.append({
                        '方案名称': '支付手续费优化',
                        '预期收益': '降低手续费0.5%-2%',
                        '实施难度': '低',
                        '具体建议': (
                            f"当前手续费率约为{fee_rate:.1f}%，偏高。"
                            "建议：1) 更换支付通道，对比不同支付服务商费率；"
                            "2) 提高单笔订单金额以降低单位手续费占比；"
                            "3) 与支付服务商谈判获取更优费率。"
                        ),
                        '优先级': 60
                    })

            # ---- 运费分析 ----
            if '运费' in data.columns:
                shipping_total = data['运费'].sum()
                shipping_rate = (shipping_total / revenue * 100) if revenue > 0 else 0

                priority = 65
                suggestion = (
                    f"当前运费占比约为{shipping_rate:.1f}%。"
                    "建议优化物流方案，对比多家物流商报价。"
                )

                if shipping_rate > 20:
                    priority = 80
                    suggestion = (
                        f"当前运费占比{shipping_rate:.1f}%过高，严重侵蚀利润。"
                        "建议：1) 优化产品包装，减轻重量和体积；"
                        "2) 考虑海外仓备货模式，降低单件物流成本；"
                        "3) 对低客单价商品适当提价或设置包邮门槛；"
                        "4) 与物流商谈更优的合约价。"
                    )
                elif shipping_rate < 10:
                    priority = 45
                    suggestion = f"当前运费占比{shipping_rate:.1f}%，处于健康水平。"

                strategies.append({
                    '方案名称': '物流成本优化',
                    '预期收益': f'降低运费占比{max(1, int(shipping_rate * 0.15))}-{max(3, int(shipping_rate * 0.3))}个百分点',
                    '实施难度': '中',
                    '具体建议': suggestion,
                    '优先级': priority
                })

        except Exception as e:
            print(f"[StrategyAdvisor] 成本控制策略异常: {e}")

        return strategies

    def _platform_selection_strategy(self, data: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """平台选择优化策略"""
        try:
            if '平台' not in data.columns:
                return None

            platform_stats = data.groupby('平台').agg({
                '订单金额': 'sum',
                '佣金': 'sum',
                '实际到账': 'sum' if '实际到账' in data.columns else '订单金额',
                '订单号': 'count'
            }).rename(columns={'订单号': '订单数'})

            if len(platform_stats) < 2:
                # 只有一个平台，建议拓展
                single_platform = platform_stats.index[0] if len(platform_stats) > 0 else '当前平台'
                return {
                    '方案名称': '多平台布局拓展',
                    '预期收益': '新增营收15%-40%',
                    '实施难度': '高',
                    '具体建议': (
                        f"当前仅在{single_platform}运营，平台风险集中。"
                        "建议拓展1-2个互补平台，如Amazon、eBay、Shopee、TikTok Shop等。"
                        "选择与现有品类匹配度高、佣金率低、目标客群重合的平台优先试点。"
                    ),
                    '优先级': 72
                }

            # 多平台对比
            platform_stats['实际利润率'] = (
                platform_stats['实际到账'] / platform_stats['订单金额'] * 100
            ).round(2)

            platform_stats['佣金率'] = (
                platform_stats['佣金'] / platform_stats['订单金额'] * 100
            ).round(2)

            best_platform = platform_stats['实际利润率'].idxmax()
            worst_platform = platform_stats['实际利润率'].idxmin()
            profit_diff = platform_stats['实际利润率'].max() - platform_stats['实际利润率'].min()

            priority = 68
            suggestion = (
                f"当前运营{len(platform_stats)}个平台。"
                f"利润率最高的平台是{best_platform}（{platform_stats.loc[best_platform, '实际利润率']:.1f}%），"
                f"最低的是{worst_platform}（{platform_stats.loc[worst_platform, '实际利润率']:.1f}%），"
                f"差距达{profit_diff:.1f}个百分点。"
            )

            if profit_diff > 10:
                priority = 82
                suggestion += (
                    " 平台间利润率差异显著，建议：1) 将更多资源和优质商品投向高利润平台；"
                    "2) 分析低利润平台的问题，优化选品和定价；"
                    "3) 若低利润平台持续亏损，考虑收缩或退出。"
                )

            return {
                '方案名称': '平台结构优化',
                '预期收益': f'整体利润率提升{max(2, int(profit_diff * 0.3))}-{max(5, int(profit_diff * 0.5))}个百分点',
                '实施难度': '中',
                '具体建议': suggestion,
                '优先级': priority
            }

        except Exception as e:
            print(f"[StrategyAdvisor] 平台选择策略异常: {e}")
            return None

    def _category_optimization_strategy(self, data: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """品类优化策略"""
        try:
            if 'SKU' not in data.columns or '订单金额' not in data.columns:
                return None

            # 按SKU统计
            sku_stats = data.groupby('SKU').agg({
                '订单金额': 'sum',
                '数量': 'sum',
                '实际到账': 'sum' if '实际到账' in data.columns else '订单金额',
                '订单号': 'count'
            }).rename(columns={'订单号': '订单数'})

            if len(sku_stats) < 5:
                return None

            sku_stats['利润率'] = (sku_stats['实际到账'] / sku_stats['订单金额'] * 100).round(2)

            # 按销售额排序
            sku_by_revenue = sku_stats.sort_values('订单金额', ascending=False)

            # 计算帕累托（80/20）
            total_revenue = sku_stats['订单金额'].sum()
            cumulative = 0
            top_skus_count = 0
            for _, row in sku_by_revenue.iterrows():
                cumulative += row['订单金额']
                top_skus_count += 1
                if cumulative >= total_revenue * 0.8:
                    break

            top_revenue_ratio = (top_skus_count / len(sku_stats) * 100) if len(sku_stats) > 0 else 0

            # 找出高利润低销量和低利润高销量的SKU
            median_profit = sku_stats['利润率'].median()
            median_volume = sku_stats['订单数'].median()

            high_profit_low_volume = sku_stats[
                (sku_stats['利润率'] > median_profit) & (sku_stats['订单数'] < median_volume)
            ]
            low_profit_high_volume = sku_stats[
                (sku_stats['利润率'] < median_profit) & (sku_stats['订单数'] > median_volume)
            ]

            suggestion_parts = [
                f"当前共{len(sku_stats)}个SKU，其中TOP {top_skus_count}个SKU贡献了80%的销售额"
                f"（占SKU总数的{top_revenue_ratio:.0f}%），符合帕累托法则。"
            ]

            if len(high_profit_low_volume) > 0:
                top_gems = high_profit_low_volume.sort_values('利润率', ascending=False).head(3).index.tolist()
                suggestion_parts.append(
                    f"发现{len(high_profit_low_volume)}个高利润低销量SKU（潜力款），如{', '.join(top_gems)}。"
                    "建议加大推广力度，提升曝光和销量。"
                )

            if len(low_profit_high_volume) > 0:
                drain_skus = low_profit_high_volume.sort_values('利润率').head(3).index.tolist()
                suggestion_parts.append(
                    f"发现{len(low_profit_high_volume)}个低利润高销量SKU（引流款/亏损款），如{', '.join(drain_skus)}。"
                    "建议评估是否提价或优化成本，若无法改善可考虑下架。"
                )

            return {
                '方案名称': '品类结构优化',
                '预期收益': '整体利润率提升3%-10%',
                '实施难度': '中',
                '具体建议': ' '.join(suggestion_parts),
                '优先级': 78
            }

        except Exception as e:
            print(f"[StrategyAdvisor] 品类优化策略异常: {e}")
            return None

    def _refund_reduction_strategy(self, data: pd.DataFrame) -> Optional[Dict[str, Any]]:
        """退款率优化策略"""
        try:
            if '退款金额' not in data.columns or '订单金额' not in data.columns:
                return None

            refund_total = data['退款金额'].sum()
            revenue_total = data['订单金额'].sum()
            refund_rate = (refund_total / revenue_total * 100) if revenue_total > 0 else 0

            if refund_rate <= 1:
                return {
                    '方案名称': '退款率优化',
                    '预期收益': '维持低退款率',
                    '实施难度': '低',
                    '具体建议': f"当前退款率约为{refund_rate:.1f}%，处于优秀水平。继续保持产品质量和服务水准。",
                    '优先级': 30
                }

            priority = 55
            suggestion = (
                f"当前退款率约为{refund_rate:.1f}%。"
                "建议分析退款原因，针对性优化产品描述、图片和尺寸说明，降低预期偏差。"
            )

            if refund_rate > 5:
                priority = 78
                suggestion = (
                    f"当前退款率{refund_rate:.1f}%偏高，严重影响利润。"
                    "建议：1) 分析退款订单的商品分布，找出高退款率SKU并排查原因；"
                    "2) 优化产品详情页，确保描述与实物一致；"
                    "3) 加强品控，减少质量问题导致的退款；"
                    "4) 提供更清晰的尺码/规格指南。"
                )
            elif refund_rate > 10:
                priority = 90

            return {
                '方案名称': '退款率降低计划',
                '预期收益': f'减少退款损失{max(1, int(refund_rate * 0.3))}-{max(3, int(refund_rate * 0.5))}个百分点',
                '实施难度': '中',
                '具体建议': suggestion,
                '优先级': priority
            }

        except Exception as e:
            print(f"[StrategyAdvisor] 退款优化策略异常: {e}")
            return None

    def platform_comparison_simulation(self, target_platforms: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        模拟不同平台的收益对比

        Args:
            target_platforms: 目标平台列表，为空则使用数据中的平台

        Returns:
            各平台对比列表，包含：
            {平台名称, 预估佣金率, 预估净利润, 推荐指数}
        """
        results = []

        try:
            data = self._get_valid_data()

            # 默认平台佣金率参考（行业基准）
            default_platform_rates = {
                'Amazon': 15.0,
                'eBay': 12.0,
                'Shopee': 6.0,
                'Lazada': 5.0,
                'TikTok Shop': 5.0,
                '速卖通': 8.0,
                'Wish': 15.0,
                '独立站': 3.0,
                'Shopify': 2.9,
            }

            # 确定要模拟的平台
            platforms_to_simulate = []
            if target_platforms and len(target_platforms) > 0:
                platforms_to_simulate = target_platforms
            elif len(self._platform_list) > 0:
                platforms_to_simulate = self._platform_list
            else:
                platforms_to_simulate = list(default_platform_rates.keys())[:5]

            # 计算当前数据的平均客单价和销量基准
            avg_order_value = 0
            total_orders = 0
            base_profit_rate = 0

            if not data.empty and '订单金额' in data.columns:
                avg_order_value = float(data['订单金额'].mean())
                total_orders = len(data)

                if '实际到账' in data.columns:
                    base_profit_rate = float(data['实际到账'].sum() / data['订单金额'].sum() * 100) \
                        if data['订单金额'].sum() > 0 else 50
                else:
                    base_profit_rate = 55.0

            # 如果没有数据，使用默认基准
            if avg_order_value <= 0:
                avg_order_value = 200.0  # 默认客单价
                total_orders = 1000      # 默认订单数
                base_profit_rate = 55.0  # 默认利润率

            for platform in platforms_to_simulate:
                try:
                    # 获取预估佣金率
                    commission_rate = None

                    # 优先从数据中计算
                    if not data.empty and '平台' in data.columns and platform in data['平台'].values:
                        platform_data = data[data['平台'] == platform]
                        if '佣金' in platform_data.columns and platform_data['订单金额'].sum() > 0:
                            commission_rate = float(
                                platform_data['佣金'].sum() / platform_data['订单金额'].sum() * 100
                            )

                    # 从默认表中查找
                    if commission_rate is None:
                        commission_rate = default_platform_rates.get(platform, 10.0)

                    # 预估其他费用（手续费约2-4%，运费约10-20%）
                    payment_fee_rate = 3.0  # 支付手续费
                    shipping_rate = 15.0    # 运费占比

                    # 根据平台特性调整
                    platform_adjustments = {
                        'Amazon': {'shipping': 18.0, 'payment': 3.5, 'volume_factor': 1.2},
                        'eBay': {'shipping': 16.0, 'payment': 3.0, 'volume_factor': 0.9},
                        'Shopee': {'shipping': 12.0, 'payment': 2.5, 'volume_factor': 0.8},
                        'Lazada': {'shipping': 13.0, 'payment': 2.5, 'volume_factor': 0.7},
                        'TikTok Shop': {'shipping': 14.0, 'payment': 2.8, 'volume_factor': 1.1},
                        '速卖通': {'shipping': 14.0, 'payment': 2.5, 'volume_factor': 0.85},
                        '独立站': {'shipping': 15.0, 'payment': 3.0, 'volume_factor': 0.6},
                        'Shopify': {'shipping': 15.0, 'payment': 2.9, 'volume_factor': 0.65},
                    }

                    adj = platform_adjustments.get(platform, {'shipping': 15.0, 'payment': 3.0, 'volume_factor': 1.0})
                    shipping_rate = adj['shipping']
                    payment_fee_rate = adj['payment']
                    volume_factor = adj['volume_factor']

                    # 计算预估净利润率
                    estimated_profit_rate = 100 - commission_rate - payment_fee_rate - shipping_rate

                    # 预估净利润（基于基准订单量和客单价）
                    estimated_profit = round(
                        avg_order_value * total_orders * volume_factor * estimated_profit_rate / 100,
                        2
                    )

                    # 计算推荐指数（综合考虑利润率、流量潜力、竞争程度）
                    # 利润率权重50%，流量潜力30%，竞争程度20%
                    profit_score = min(100, estimated_profit_rate * 2)  # 利润率越高分越高
                    traffic_score = min(100, volume_factor * 80)         # 流量潜力
                    competition_score = max(20, 100 - commission_rate * 3)  # 竞争程度（佣金率低代表竞争可能较小）

                    recommendation_index = round(
                        profit_score * 0.5 + traffic_score * 0.3 + competition_score * 0.2,
                        1
                    )

                    results.append({
                        '平台名称': platform,
                        '预估佣金率': round(commission_rate, 2),
                        '预估净利润率': round(estimated_profit_rate, 2),
                        '预估净利润': estimated_profit,
                        '推荐指数': recommendation_index
                    })

                except Exception as e:
                    print(f"[StrategyAdvisor] 平台{platform}模拟异常: {e}")
                    continue

            # 按推荐指数排序
            results.sort(key=lambda x: x['推荐指数'], reverse=True)

        except Exception as e:
            print(f"[StrategyAdvisor] 平台对比模拟异常: {e}")

        return results

    def pricing_strategy(self, sku: Optional[str] = None) -> Dict[str, Any]:
        """
        定价策略分析

        Args:
            sku: 指定SKU，为空则分析整体

        Returns:
            定价分析结果，包含：
            {当前均价, 建议价格区间, 价格弹性分析, 竞品参考}
        """
        result = {
            '当前均价': 0.0,
            '建议价格区间': [0.0, 0.0],
            '价格弹性分析': {},
            '竞品参考': []
        }

        try:
            data = self._get_valid_data()

            if data.empty or '订单金额' not in data.columns:
                return self._default_pricing_strategy(sku)

            # 过滤指定SKU
            target_data = data
            if sku and 'SKU' in data.columns:
                target_data = data[data['SKU'].astype(str) == str(sku)]
                if target_data.empty:
                    # SKU不存在，返回默认
                    return self._default_pricing_strategy(sku)

            # 当前均价
            avg_price = float(target_data['订单金额'].mean()) if len(target_data) > 0 else 0
            price_std = float(target_data['订单金额'].std()) if len(target_data) > 1 else avg_price * 0.1
            median_price = float(target_data['订单金额'].median()) if len(target_data) > 0 else 0

            result['当前均价'] = round(avg_price, 2)

            # 计算当前利润率
            profit_rate = 0
            if '实际到账' in target_data.columns and target_data['订单金额'].sum() > 0:
                profit_rate = float(target_data['实际到账'].sum() / target_data['订单金额'].sum() * 100)

            # 建议价格区间
            # 基于利润率和价格分布给出建议
            if profit_rate < 30:
                # 利润率低，建议上调
                lower = round(avg_price * 1.05, 2)
                upper = round(avg_price * 1.20, 2)
            elif profit_rate < 50:
                # 中等利润率，微调
                lower = round(avg_price * 0.95, 2)
                upper = round(avg_price * 1.10, 2)
            else:
                # 高利润率，可以考虑降价冲量
                lower = round(avg_price * 0.85, 2)
                upper = round(avg_price * 1.05, 2)

            result['建议价格区间'] = [lower, upper]

            # 价格弹性分析
            # 模拟不同价格下的预期销量和利润
            elasticity_data = {}
            price_points = [-15, -10, -5, 0, 5, 10, 15, 20]

            # 估算价格弹性系数（默认-1.2，即价格上涨10%，销量下降12%）
            # 基于实际数据估算（如果有足够的数据点）
            elasticity = -1.2

            # 尝试从数据中估算价格弹性（如果有足够的价格波动）
            try:
                if len(target_data) >= 10 and '数量' in target_data.columns:
                    # 简单的价格-数量相关性分析
                    price_qty = target_data[['订单金额', '数量']].dropna()
                    if len(price_qty) >= 10 and price_qty['订单金额'].std() > 0:
                        # 归一化后计算相关系数
                        price_norm = (price_qty['订单金额'] - price_qty['订单金额'].mean()) / price_qty['订单金额'].std()
                        qty_norm = (price_qty['数量'] - price_qty['数量'].mean()) / (price_qty['数量'].std() or 1)
                        corr = float(price_norm.corr(qty_norm))
                        if not np.isnan(corr) and abs(corr) > 0.1:
                            elasticity = corr * 1.5  # 调整比例
            except Exception:
                pass

            current_volume = float(target_data['数量'].sum()) if '数量' in target_data.columns else len(target_data)
            current_revenue = float(target_data['订单金额'].sum())

            for pct in price_points:
                new_price = avg_price * (1 + pct / 100)
                # 价格弹性公式: Q2 = Q1 * (1 + E * P%)
                volume_change = 1 + elasticity * (pct / 100)
                new_volume = current_volume * max(0.1, volume_change)
                new_revenue = new_price * new_volume

                # 估算利润变化（假设可变成本率不变）
                variable_cost_rate = 1 - (profit_rate / 100) if profit_rate > 0 else 0.6
                new_profit = new_revenue * (1 - variable_cost_rate)

                elasticity_data[f'{pct:+d}%'] = {
                    '对应价格': round(new_price, 2),
                    '预估销量变化': f'{round((volume_change - 1) * 100, 1):+}%',
                    '预估利润变化': f'{round((new_profit / (current_revenue * profit_rate / 100) - 1) * 100, 1):+}%'
                    if profit_rate > 0 else '需更多数据'
                }

            result['价格弹性分析'] = {
                '价格弹性系数': round(elasticity, 2),
                '弹性解读': self._interpret_elasticity(elasticity),
                '各价格点模拟': elasticity_data
            }

            # 竞品参考价格（基于同类商品的价格分布）
            try:
                competitor_prices = []
                if 'SKU' in data.columns and len(data) > 0:
                    # 模拟竞品价格：基于整体价格分布生成参考
                    all_prices = data['订单金额'].dropna().values
                    if len(all_prices) > 0:
                        p25 = float(np.percentile(all_prices, 25))
                        p50 = float(np.percentile(all_prices, 50))
                        p75 = float(np.percentile(all_prices, 75))

                        competitor_prices = [
                            {'定位': '经济型', '价格区间': [round(p25 * 0.8, 2), round(p25, 2)]},
                            {'定位': '中端型', '价格区间': [round(p25, 2), round(p50, 2)]},
                            {'定位': '品质型', '价格区间': [round(p50, 2), round(p75, 2)]},
                            {'定位': '高端型', '价格区间': [round(p75, 2), round(p75 * 1.3, 2)]},
                        ]
                result['竞品参考'] = competitor_prices
            except Exception:
                pass

            # 补充分析维度
            result['分析对象'] = sku if sku else '整体商品'
            result['样本量'] = len(target_data)
            result['价格中位数'] = round(median_price, 2)
            result['价格标准差'] = round(price_std, 2)

        except Exception as e:
            print(f"[StrategyAdvisor] 定价策略分析异常: {e}")
            result = self._default_pricing_strategy(sku)

        return result

    def _default_pricing_strategy(self, sku: Optional[str] = None) -> Dict[str, Any]:
        """默认定价策略（数据不足时）"""
        return {
            '分析对象': sku if sku else '整体商品',
            '当前均价': 0.0,
            '建议价格区间': [0.0, 0.0],
            '价格弹性分析': {
                '价格弹性系数': -1.2,
                '弹性解读': '数据不足，使用行业默认值。通常跨境电商价格弹性在-0.8至-1.5之间。',
                '各价格点模拟': {}
            },
            '竞品参考': [],
            '样本量': 0,
            '说明': '数据不足，无法生成精准定价建议。建议积累更多订单数据后再进行分析。'
        }

    def _interpret_elasticity(self, elasticity: float) -> str:
        """解读价格弹性系数"""
        try:
            if elasticity >= 0:
                return "弹性为正，价格与销量正相关，可能是奢侈品或数据异常，需进一步验证。"
            elif abs(elasticity) < 0.5:
                return "需求缺乏弹性，价格变动对销量影响较小，可考虑适当提价。"
            elif abs(elasticity) < 1.0:
                return "需求相对缺乏弹性，提价可能带来总收益增加。"
            elif abs(elasticity) < 1.5:
                return "需求具有单位弹性，价格与销量变化比例相近，需综合评估。"
            else:
                return "需求富有弹性，价格变动对销量影响较大，降价可能带来总收益增加。"
        except Exception:
            return "无法解读"

    def get_top_recommendations(self, top_n: int = 5) -> List[Dict[str, Any]]:
        """
        返回优先级最高的Top N建议

        Args:
            top_n: 返回的建议数量，默认5

        Returns:
            按优先级排序的建议列表
        """
        try:
            all_strategies = self.profit_boost_strategies()

            # 按优先级排序并取前N个
            sorted_strategies = sorted(
                all_strategies,
                key=lambda x: x.get('优先级', 0),
                reverse=True
            )

            return sorted_strategies[:top_n]

        except Exception as e:
            print(f"[StrategyAdvisor] 获取Top推荐异常: {e}")
            return []

    @property
    def platform_list(self) -> List[str]:
        """获取数据中的平台列表"""
        return self._platform_list.copy()

    @property
    def sku_list(self) -> List[str]:
        """获取数据中的SKU列表"""
        return self._sku_list.copy()

    @property
    def is_valid(self) -> bool:
        """数据是否有效"""
        return self._is_valid

    def summary(self) -> Dict[str, Any]:
        """
        生成数据概览摘要

        Returns:
            数据摘要字典
        """
        try:
            if self.df is None or not self._is_valid:
                return {
                    '状态': '无效数据',
                    '订单总数': 0,
                    '平台数': 0,
                    'SKU数': 0,
                    '总销售额': 0,
                    '说明': '数据为空或缺少必要列，请检查数据格式。'
                }

            data = self._get_valid_data()
            total_orders = len(data)
            total_revenue = float(data['订单金额'].sum()) if '订单金额' in data.columns else 0
            total_actual = float(data['实际到账'].sum()) if '实际到账' in data.columns else 0
            total_commission = float(data['佣金'].sum()) if '佣金' in data.columns else 0
            total_shipping = float(data['运费'].sum()) if '运费' in data.columns else 0
            total_refund = float(data['退款金额'].sum()) if '退款金额' in data.columns else 0

            profit_rate = (total_actual / total_revenue * 100) if total_revenue > 0 else 0
            commission_rate = (total_commission / total_revenue * 100) if total_revenue > 0 else 0
            shipping_rate = (total_shipping / total_revenue * 100) if total_revenue > 0 else 0
            refund_rate = (total_refund / total_revenue * 100) if total_revenue > 0 else 0

            return {
                '状态': '正常',
                '订单总数': total_orders,
                '平台数': len(self._platform_list),
                'SKU数': len(self._sku_list),
                '总销售额': round(total_revenue, 2),
                '实际到账': round(total_actual, 2),
                '总佣金': round(total_commission, 2),
                '总运费': round(total_shipping, 2),
                '总退款': round(total_refund, 2),
                '整体利润率': round(profit_rate, 2),
                '佣金率': round(commission_rate, 2),
                '运费占比': round(shipping_rate, 2),
                '退款率': round(refund_rate, 2)
            }

        except Exception as e:
            print(f"[StrategyAdvisor] 生成摘要异常: {e}")
            return {
                '状态': '异常',
                '订单总数': 0,
                '说明': f'数据处理异常: {str(e)}'
            }


# ========== 使用示例 ==========
if __name__ == '__main__':
    # 构造示例数据
    sample_data = {
        '订单号': [f'ORD{i:06d}' for i in range(1, 101)],
        '平台': (['Amazon'] * 40 + ['eBay'] * 30 + ['Shopee'] * 20 + ['TikTok Shop'] * 10),
        '商品名称': (['无线蓝牙耳机'] * 25 + ['手机壳'] * 20 + ['智能手表'] * 15 +
                    ['数据线'] * 20 + ['充电器'] * 20),
        'SKU': (['SKU001'] * 25 + ['SKU002'] * 20 + ['SKU003'] * 15 +
                ['SKU004'] * 20 + ['SKU005'] * 20),
        '数量': [1, 2, 1, 3, 1] * 20,
        '订单金额': [199, 49, 299, 29, 59] * 20,
        '佣金': [29.85, 5.88, 44.85, 3.48, 7.08] * 20,
        '手续费': [5.97, 1.47, 8.97, 0.87, 1.77] * 20,
        '运费': [25, 15, 35, 10, 12] * 20,
        '实际到账': [138.18, 26.65, 210.18, 14.65, 38.15] * 20,
        '退款金额': [0, 0, 299, 0, 0] * 20,
        '交易状态': (['已完成'] * 95 + ['已退款'] * 5),
        '币种': ['USD'] * 100,
        '订单时间': pd.date_range('2024-01-01', periods=100, freq='D')
    }

    df_sample = pd.DataFrame(sample_data)

    # 初始化顾问
    advisor = StrategyAdvisor(df_sample)

    print("=" * 60)
    print("数据摘要")
    print("=" * 60)
    for k, v in advisor.summary().items():
        print(f"{k}: {v}")

    print("\n" + "=" * 60)
    print("利润提升策略")
    print("=" * 60)
    for i, strategy in enumerate(advisor.profit_boost_strategies(), 1):
        print(f"\n{i}. {strategy['方案名称']}")
        print(f"   预期收益: {strategy['预期收益']}")
        print(f"   实施难度: {strategy['实施难度']}")
        print(f"   优先级: {strategy['优先级']}")
        print(f"   具体建议: {strategy['具体建议'][:80]}...")

    print("\n" + "=" * 60)
    print("平台对比模拟")
    print("=" * 60)
    for p in advisor.platform_comparison_simulation():
        print(f"\n{p['平台名称']}:")
        print(f"  预估佣金率: {p['预估佣金率']}%")
        print(f"  预估净利润率: {p['预估净利润率']}%")
        print(f"  预估净利润: {p['预估净利润']}")
        print(f"  推荐指数: {p['推荐指数']}")

    print("\n" + "=" * 60)
    print("定价策略分析 (整体)")
    print("=" * 60)
    pricing = advisor.pricing_strategy()
    print(f"当前均价: {pricing['当前均价']}")
    print(f"建议价格区间: {pricing['建议价格区间']}")
    if pricing.get('价格弹性分析'):
        print(f"价格弹性系数: {pricing['价格弹性分析']['价格弹性系数']}")
        print(f"弹性解读: {pricing['价格弹性分析']['弹性解读']}")

    print("\n" + "=" * 60)
    print("Top 5 推荐")
    print("=" * 60)
    for i, rec in enumerate(advisor.get_top_recommendations(5), 1):
        print(f"{i}. [{rec['优先级']}] {rec['方案名称']} - {rec['预期收益']}")

    # 测试空数据场景
    print("\n" + "=" * 60)
    print("空数据测试")
    print("=" * 60)
    empty_advisor = StrategyAdvisor()
    print(f"数据是否有效: {empty_advisor.is_valid}")
    print(f"策略数量: {len(empty_advisor.profit_boost_strategies())}")
    print(f"Top推荐数量: {len(empty_advisor.get_top_recommendations())}")
=======
AI策略顾问 - 利润提升方案、平台选择模拟、定价策略
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from config import PLATFORM_CONFIG


class StrategyAdvisor:
    """AI策略顾问引擎"""

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._preprocess()

    def _preprocess(self):
        """数据预处理"""
        numeric_cols = ['订单金额', '佣金', '手续费', '运费', '实际到账', '数量', '成本']
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)

    def profit_boost_strategies(self, target_increase: float = 20.0) -> Dict:
        """生成利润提升策略"""
        strategies = []
        current_profit = self.df['实际到账'].sum()
        target_profit = current_profit * (1 + target_increase / 100)
        gap = target_profit - current_profit

        # 策略1：提高定价
        if '订单金额' in self.df.columns and len(self.df) > 0:
            avg_order = self.df['订单金额'].mean()
            price_increase_needed = (gap / len(self.df)) / avg_order * 100 if avg_order > 0 else 0

            if price_increase_needed < 30:  # 合理的提价范围
                strategies.append({
                    "策略名称": "优化定价策略",
                    "策略描述": f"将平均订单金额提升{price_increase_needed:.1f}%",
                    "具体操作": [
                        "分析竞品定价，找到提价空间",
                        "对高需求SKU进行5-10%提价测试",
                        "推出捆绑销售套餐提升客单价"
                    ],
                    "预期效果": f"月利润提升{target_increase:.0f}%",
                    "实施难度": "低",
                    "风险等级": "低",
                    "预估收益": f"{gap:.2f}"
                })

        # 策略2：降低费用
        if '佣金' in self.df.columns and '手续费' in self.df.columns:
            total_fees = self.df['佣金'].sum() + self.df['手续费'].sum()
            if total_fees > 0:
                fee_reduction_potential = total_fees * 0.15  # 假设可降低15%
                if fee_reduction_potential > gap * 0.3:
                    strategies.append({
                        "策略名称": "优化费用结构",
                        "策略描述": "通过谈判和优化降低平台费用",
                        "具体操作": [
                            "与平台谈判降低佣金率",
                            "优化物流方案降低运费",
                            "使用平台促销活动减少手续费"
                        ],
                        "预期效果": f"月费用降低15%，利润增加{fee_reduction_potential:.2f}",
                        "实施难度": "中",
                        "风险等级": "低",
                        "预估收益": f"{fee_reduction_potential:.2f}"
                    })

        # 策略3：拓展高利润平台
        if '平台' in self.df.columns:
            platform_profit = self.df.groupby('平台')['实际到账'].sum()
            if len(platform_profit) > 1:
                best_platform = platform_profit.idxmax()
                worst_platform = platform_profit.idxmin()
                profit_gap = platform_profit.max() - platform_profit.min()

                strategies.append({
                    "策略名称": "平台资源再分配",
                    "策略描述": f"将资源从{worst_platform}转向{best_platform}",
                    "具体操作": [
                        f"逐步减少{worst_platform}的广告投入",
                        f"增加{best_platform}的SKU上架数量",
                        "测试新平台的利润空间"
                    ],
                    "预期效果": f"优化后月利润可提升{profit_gap * 0.3:.2f}",
                    "实施难度": "中",
                    "风险等级": "中",
                    "预估收益": f"{profit_gap * 0.3:.2f}"
                })

        # 策略4：SKU优化
        if 'SKU' in self.df.columns:
            sku_stats = self.df.groupby('SKU').agg({
                '实际到账': 'sum',
                '订单金额': 'sum',
                '数量': 'sum'
            }).reset_index()
            sku_stats['利润率'] = sku_stats['实际到账'] / sku_stats['订单金额'].clip(lower=0.01)

            low_profit_skus = sku_stats[sku_stats['利润率'] < 0.1]
            if len(low_profit_skus) > 0:
                potential_gain = low_profit_skus['订单金额'].sum() * 0.05
                strategies.append({
                    "策略名称": "SKU结构优化",
                    "策略描述": f"优化{len(low_profit_skus)}个低利润SKU",
                    "具体操作": [
                        "下架或替换利润率低于10%的SKU",
                        "集中资源推广高利润SKU",
                        "开发新品替代亏损SKU"
                    ],
                    "预期效果": f"SKU利润率提升，月利润增加{potential_gain:.2f}",
                    "实施难度": "中",
                    "风险等级": "中",
                    "预估收益": f"{potential_gain:.2f}"
                })

        # 策略5：提升转化率（如果有流量数据）
        if '访客数' in self.df.columns and '订单金额' in self.df.columns:
            conversion_rate = len(self.df) / self.df['访客数'].sum() * 100
            if conversion_rate < 3:  # 行业平均约2-3%
                potential_orders = self.df['访客数'].sum() * 0.005  # 提升0.5%
                avg_order_value = self.df['订单金额'].mean()
                potential_revenue = potential_orders * avg_order_value
                strategies.append({
                    "策略名称": "提升转化率",
                    "策略描述": f"当前转化率{conversion_rate:.1f}%，目标提升至{conversion_rate+0.5:.1f}%",
                    "具体操作": [
                        "优化产品详情页和主图",
                        "设置限时促销活动",
                        "改善客户评价和问答"
                    ],
                    "预期效果": f"月订单增加{potential_orders:.0f}单，利润增加{potential_revenue*0.15:.2f}",
                    "实施难度": "低",
                    "风险等级": "低",
                    "预估收益": f"{potential_revenue*0.15:.2f}"
                })

        return {
            "当前月利润": f"{current_profit:.2f}",
            "目标月利润": f"{target_profit:.2f}",
            "利润缺口": f"{gap:.2f}",
            "策略列表": strategies,
            "最优策略": strategies[0] if strategies else None
        }

    def platform_comparison_simulation(self, platforms: List[str] = None) -> Dict:
        """平台选择模拟对比"""
        if platforms is None:
            platforms = list(PLATFORM_CONFIG.keys())[:5]

        simulation_results = []

        # 假设测试订单金额
        test_amount = 1000

        for platform in platforms:
            if platform not in PLATFORM_CONFIG:
                continue

            config = PLATFORM_CONFIG[platform]
            commission_rate = config.get("commission", 0.15)
            logistics_rate = config.get("logistics_rate", 0.1)
            payment_rate = config.get("payment_rate", 0.02)
            vat_rate = config.get("vat_rate", 0.2)

            # 计算各项费用
            commission = test_amount * commission_rate
            logistics = test_amount * logistics_rate
            payment = test_amount * payment_rate
            vat = (test_amount - commission) * vat_rate / (1 + vat_rate) if vat_rate > 0 else 0

            total_fees = commission + logistics + payment + vat
            net_profit = test_amount - total_fees
            profit_rate = (net_profit / test_amount) * 100

            simulation_results.append({
                "平台": platform,
                "测试金额": test_amount,
                "佣金": f"{commission:.2f} ({commission_rate*100:.0f}%)",
                "物流费": f"{logistics:.2f} ({logistics_rate*100:.0f}%)",
                "支付费": f"{payment:.2f} ({payment_rate*100:.1f}%)",
                "VAT": f"{vat:.2f}",
                "总费用": f"{total_fees:.2f}",
                "净利润": f"{net_profit:.2f}",
                "利润率": f"{profit_rate:.1f}%",
                "综合评分": self._calculate_platform_score(profit_rate, commission_rate, logistics_rate)
            })

        # 排序：按利润率从高到低
        simulation_results.sort(key=lambda x: float(x["利润率"].replace("%", "")), reverse=True)

        return {
            "模拟结果": simulation_results,
            "推荐平台": simulation_results[0]["平台"] if simulation_results else None,
            "最差平台": simulation_results[-1]["平台"] if simulation_results else None
        }

    def _calculate_platform_score(self, profit_rate: float, commission: float, logistics: float) -> str:
        """计算平台综合评分"""
        score = profit_rate * 0.5 + (1 - commission) * 30 + (1 - logistics) * 20
        if score >= 80:
            return "A级（推荐）"
        elif score >= 60:
            return "B级（可考虑）"
        else:
            return "C级（谨慎）"

    def pricing_strategy(self, sku: str = None) -> Dict:
        """定价策略建议"""
        if sku and 'SKU' in self.df.columns:
            sku_df = self.df[self.df['SKU'] == sku]
            if len(sku_df) == 0:
                return {"错误": f"SKU {sku} 不存在"}
        else:
            sku_df = self.df

        if '订单金额' not in sku_df.columns or '实际到账' not in sku_df.columns:
            return {"错误": "缺少必要的数据列"}

        avg_price = sku_df['订单金额'].mean()
        avg_profit = sku_df['实际到账'].mean()
        profit_margin = (avg_profit / avg_price * 100) if avg_price > 0 else 0

        # 建议定价区间
        suggestions = []

        # 基于利润率的建议
        if profit_margin < 10:
            suggestions.append({
                "类型": "提价建议",
                "当前利润率": f"{profit_margin:.1f}%",
                "建议定价": f"{avg_price * 1.15:.2f}",
                "理由": "利润率过低，建议提价15%测试市场反应",
                "风险": "可能降低转化率，建议小批量测试"
            })
        elif profit_margin > 30:
            suggestions.append({
                "类型": "竞争优势",
                "当前利润率": f"{profit_margin:.1f}%",
                "建议": "利润率健康，可考虑降价5-10%抢占市场份额",
                "理由": "有降价空间，提升竞争力"
            })

        # 基于历史数据的建议
        if '日期' in sku_df.columns and len(sku_df) > 30:
            sku_df = sku_df.sort_values('日期')
            recent_avg = sku_df.tail(10)['订单金额'].mean()
            old_avg = sku_df.head(10)['订单金额'].mean()

            if recent_avg > old_avg * 1.1:
                suggestions.append({
                    "类型": "趋势分析",
                    "发现": "近期定价呈上升趋势",
                    "建议": "市场需求旺盛，可继续提价5%",
                    "数据支持": f"近期均价{recent_avg:.2f} vs 早期均价{old_avg:.2f}"
                })
            elif recent_avg < old_avg * 0.9:
                suggestions.append({
                    "类型": "趋势分析",
                    "发现": "近期定价呈下降趋势",
                    "建议": "市场竞争加剧，建议优化成本或差异化定位",
                    "数据支持": f"近期均价{recent_avg:.2f} vs 早期均价{old_avg:.2f}"
                })

        return {
            "当前均价": f"{avg_price:.2f}",
            "当前利润率": f"{profit_margin:.1f}%",
            "建议列表": suggestions,
            "定价区间": {
                "保守": f"{avg_price * 0.95:.2f}",
                "当前": f"{avg_price:.2f}",
                "激进": f"{avg_price * 1.15:.2f}"
            }
        }

    def scenario_simulation(self, scenario_type: str, params: Dict) -> Dict:
        """场景模拟"""
        if scenario_type == "price_change":
            return self._simulate_price_change(params)
        elif scenario_type == "platform_switch":
            return self._simulate_platform_switch(params)
        elif scenario_type == "cost_reduction":
            return self._simulate_cost_reduction(params)
        else:
            return {"错误": "未知的模拟类型"}

    def _simulate_price_change(self, params: Dict) -> Dict:
        """模拟价格变动影响"""
        price_change = params.get("price_change", 10)  # 默认提价10%
        elasticity = params.get("elasticity", -1.5)  # 价格弹性，默认-1.5

        current_revenue = self.df['订单金额'].sum()
        current_orders = len(self.df)
        current_profit = self.df['实际到账'].sum()

        # 计算新订单量（价格弹性）
        new_orders = int(current_orders * (1 + elasticity * price_change / 100))
        new_orders = max(new_orders, int(current_orders * 0.5))  # 最低保留50%

        # 计算新收入和利润
        avg_price = current_revenue / current_orders if current_orders > 0 else 0
        new_avg_price = avg_price * (1 + price_change / 100)
        new_revenue = new_orders * new_avg_price

        # 假设利润率不变
        profit_margin = current_profit / current_revenue if current_revenue > 0 else 0
        new_profit = new_revenue * profit_margin

        return {
            "模拟场景": f"价格变动{price_change:+.0f}%",
            "当前状态": {
                "订单量": current_orders,
                "收入": f"{current_revenue:.2f}",
                "利润": f"{current_profit:.2f}"
            },
            "模拟结果": {
                "订单量": new_orders,
                "收入": f"{new_revenue:.2f}",
                "利润": f"{new_profit:.2f}"
            },
            "变化": {
                "订单量": f"{(new_orders - current_orders) / current_orders * 100:+.1f}%",
                "收入": f"{(new_revenue - current_revenue) / current_revenue * 100:+.1f}%",
                "利润": f"{(new_profit - current_profit) / current_profit * 100:+.1f}%"
            },
            "建议": "提价有利可图" if new_profit > current_profit else "提价会减少利润，建议维持或降价"
        }

    def _simulate_platform_switch(self, params: Dict) -> Dict:
        """模拟平台切换影响"""
        from_platform = params.get("from_platform", "Amazon")
        to_platform = params.get("to_platform", "TikTok Shop")
        order_amount = params.get("order_amount", 10000)

        if from_platform not in PLATFORM_CONFIG or to_platform not in PLATFORM_CONFIG:
            return {"错误": "平台配置不存在"}

        from_config = PLATFORM_CONFIG[from_platform]
        to_config = PLATFORM_CONFIG[to_platform]

        # 计算原平台利润
        from_fees = order_amount * (from_config.get("commission", 0.15) +
                                     from_config.get("logistics_rate", 0.1) +
                                     from_config.get("payment_rate", 0.02))
        from_profit = order_amount - from_fees

        # 计算新平台利润
        to_fees = order_amount * (to_config.get("commission", 0.15) +
                                   to_config.get("logistics_rate", 0.1) +
                                   to_config.get("payment_rate", 0.02))
        to_profit = order_amount - to_fees

        return {
            "模拟场景": f"从{from_platform}切换到{to_platform}",
            "测试金额": order_amount,
            f"{from_platform}利润": f"{from_profit:.2f}",
            f"{to_platform}利润": f"{to_profit:.2f}",
            "利润差异": f"{to_profit - from_profit:+.2f}",
            "差异比例": f"{(to_profit - from_profit) / from_profit * 100:+.1f}%",
            "建议": f"切换到{to_platform}更有利" if to_profit > from_profit else f"继续留在{from_platform}"
        }

    def _simulate_cost_reduction(self, params: Dict) -> Dict:
        """模拟成本降低影响"""
        cost_reduction = params.get("cost_reduction", 10)  # 成本降低10%

        current_cost = self.df['成本'].sum() if '成本' in self.df.columns else self.df['订单金额'].sum() * 0.6
        current_profit = self.df['实际到账'].sum()

        new_cost = current_cost * (1 - cost_reduction / 100)
        cost_saving = current_cost - new_cost
        new_profit = current_profit + cost_saving

        return {
            "模拟场景": f"成本降低{cost_reduction:.0f}%",
            "当前成本": f"{current_cost:.2f}",
            "新成本": f"{new_cost:.2f}",
            "节省金额": f"{cost_saving:.2f}",
            "当前利润": f"{current_profit:.2f}",
            "新利润": f"{new_profit:.2f}",
            "利润提升": f"{(new_profit - current_profit) / current_profit * 100:+.1f}%",
            "实施建议": [
                "与供应商谈判降低采购成本",
                "优化物流方案减少运费",
                "提高运营效率降低人力成本"
            ]
        }
>>>>>>> 2cfa2d366e0b90b52fcc7aca9cd5cabe6420670e
