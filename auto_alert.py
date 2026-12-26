# -*- coding: utf-8 -*-
"""
跨境电商财务智能体 - 自动化预警模块
纯Python/pandas实现，不依赖外部API
核心类：AutoAlertSystem
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional


class AutoAlertSystem:
    """
    跨境财务自动化预警系统

    数据列（中文）：
        订单号、平台、商品名称、SKU、数量、订单金额、佣金、手续费、
        运费、实际到账、退款金额、交易状态、币种、订单时间
    """

    # 预警阈值配置
    PROFIT_DECLINE_THRESHOLD_7D = 0.15    # 近7天利润下滑阈值（15%）
    PROFIT_DECLINE_THRESHOLD_30D = 0.10   # 近30天利润下滑阈值（10%）
    REFUND_RATE_HIGH = 0.08               # 退款率高危阈值（8%）
    REFUND_RATE_MEDIUM = 0.05             # 退款率中危阈值（5%）
    REFUND_RISE_THRESHOLD = 0.5           # 退款率上升幅度阈值（50%）
    PLATFORM_CONCENTRATION_HIGH = 0.70    # 平台集中度高危阈值（70%）
    PLATFORM_CONCENTRATION_MEDIUM = 0.60  # 平台集中度中危阈值（60%）
    SALES_DROP_THRESHOLD = 0.40           # SKU销量骤降阈值（40%）
    CASHFLOW_DELAY_DAYS = 30              # 现金流到账延迟天数阈值

    def __init__(self, df: Optional[pd.DataFrame] = None,
                 exchange_rates: Optional[Dict[str, float]] = None):
        """
        初始化预警系统

        Args:
            df: 订单数据DataFrame，列为中文
            exchange_rates: 汇率字典 {币种: 对人民币汇率}，默认为None
        """
        self.df = df if df is not None else pd.DataFrame()
        self.exchange_rates = exchange_rates if exchange_rates is not None else {}
        self._alerts_cache: List[Dict] = []

    # ==================== 公共方法 ====================

    def check_all_alerts(self) -> List[Dict]:
        """
        检查所有预警，返回预警列表

        Returns:
            预警列表，每条预警包含：
            {预警类型, 严重程度(高/中/低), 标题, 详情, 建议措施, 时间}
        """
        try:
            self._alerts_cache = []

            if self.df is None or self.df.empty:
                return self._alerts_cache

            # 依次执行各类预警检测
            self._alerts_cache.extend(self._check_profit_decline())
            self._alerts_cache.extend(self._check_refund_risk())
            self._alerts_cache.extend(self._check_platform_concentration())
            self._alerts_cache.extend(self._check_inventory_risk())
            self._alerts_cache.extend(self._check_cashflow_alerts())

            return self._alerts_cache

        except Exception as e:
            print(f"[预警系统] 检查所有预警时发生错误: {e}")
            return []

    def get_alert_summary(self) -> Dict[str, int]:
        """
        返回预警统计

        Returns:
            {高危数量, 中危数量, 低危数量, 总预警数}
        """
        try:
            alerts = self._alerts_cache if self._alerts_cache else self.check_all_alerts()
            high = sum(1 for a in alerts if a.get("严重程度") == "高")
            medium = sum(1 for a in alerts if a.get("严重程度") == "中")
            low = sum(1 for a in alerts if a.get("严重程度") == "低")
            return {
                "高危数量": high,
                "中危数量": medium,
                "低危数量": low,
                "总预警数": len(alerts),
            }
        except Exception as e:
            print(f"[预警系统] 获取预警统计时发生错误: {e}")
            return {"高危数量": 0, "中危数量": 0, "低危数量": 0, "总预警数": 0}

    # ==================== 利润下滑检测 ====================

    def _check_profit_decline(self) -> List[Dict]:
        """
        检测利润下滑趋势（对比近7天/30天）

        Returns:
            预警列表
        """
        alerts = []
        try:
            if not self._validate_columns(["订单时间", "实际到账", "订单金额", "数量"]):
                return alerts

            df = self._prepare_time_series_df()
            if df.empty:
                return alerts

            # 计算每日利润（实际到账近似为利润相关指标）
            daily = df.groupby(df["订单时间"].dt.date).agg(
                销售额=("订单金额", "sum"),
                实际到账=("实际到账", "sum"),
                订单数=("订单号", "count"),
            ).reset_index()
            daily.columns = ["日期", "销售额", "实际到账", "订单数"]
            daily = daily.sort_values("日期").reset_index(drop=True)

            if len(daily) < 2:
                return alerts

            latest_date = daily["日期"].max()

            # ---- 近7天 vs 前7天 ----
            try:
                last_7_start = latest_date - timedelta(days=6)
                prev_7_start = latest_date - timedelta(days=13)
                prev_7_end = latest_date - timedelta(days=7)

                last_7 = daily[(daily["日期"] >= last_7_start) & (daily["日期"] <= latest_date)]["实际到账"].sum()
                prev_7 = daily[(daily["日期"] >= prev_7_start) & (daily["日期"] <= prev_7_end)]["实际到账"].sum()

                if prev_7 > 0 and last_7 > 0:
                    decline_7d = (prev_7 - last_7) / prev_7
                    if decline_7d >= self.PROFIT_DECLINE_THRESHOLD_7D:
                        severity = "高" if decline_7d >= 0.25 else "中"
                        alerts.append({
                            "预警类型": "利润下滑",
                            "严重程度": severity,
                            "标题": f"近7天利润下滑{decline_7d:.1%}",
                            "详情": (f"近7天实际到账合计 {last_7:,.2f} 元，"
                                    f"前7天 {prev_7:,.2f} 元，环比下降 {decline_7d:.1%}"),
                            "建议措施": "立即排查近期销量下滑原因，检查平台政策变化、竞品动态及广告投放效果",
                            "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        })
            except Exception as e:
                print(f"[利润下滑] 7天对比计算错误: {e}")

            # ---- 近30天 vs 前30天 ----
            try:
                last_30_start = latest_date - timedelta(days=29)
                prev_30_start = latest_date - timedelta(days=59)
                prev_30_end = latest_date - timedelta(days=30)

                last_30 = daily[(daily["日期"] >= last_30_start) & (daily["日期"] <= latest_date)]["实际到账"].sum()
                prev_30 = daily[(daily["日期"] >= prev_30_start) & (daily["日期"] <= prev_30_end)]["实际到账"].sum()

                if prev_30 > 0 and last_30 > 0:
                    decline_30d = (prev_30 - last_30) / prev_30
                    if decline_30d >= self.PROFIT_DECLINE_THRESHOLD_30D:
                        severity = "高" if decline_30d >= 0.20 else "中"
                        # 避免重复（如果已有7天高危预警，则30天降级或跳过）
                        already_high = any(a["预警类型"] == "利润下滑" and a["严重程度"] == "高" for a in alerts)
                        if not already_high or severity == "高":
                            alerts.append({
                                "预警类型": "利润下滑",
                                "严重程度": severity,
                                "标题": f"近30天利润下滑{decline_30d:.1%}",
                                "详情": (f"近30天实际到账合计 {last_30:,.2f} 元，"
                                        f"前30天 {prev_30:,.2f} 元，同比下降 {decline_30d:.1%}"),
                                "建议措施": "深入分析月度销售趋势，评估产品生命周期，考虑拓展新平台或开发新品",
                                "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            })
            except Exception as e:
                print(f"[利润下滑] 30天对比计算错误: {e}")

            return alerts

        except Exception as e:
            print(f"[利润下滑] 检测异常: {e}")
            return []

    # ==================== 退款风险检测 ====================

    def _check_refund_risk(self) -> List[Dict]:
        """
        检测退款率异常上升

        Returns:
            预警列表
        """
        alerts = []
        try:
            if not self._validate_columns(["订单金额", "退款金额"]):
                return alerts

            df = self.df.copy()

            # 总体退款率
            total_sales = df["订单金额"].sum() if "订单金额" in df.columns else 0
            total_refund = df["退款金额"].sum() if "退款金额" in df.columns else 0

            if total_sales <= 0:
                return alerts

            overall_refund_rate = total_refund / total_sales if total_sales > 0 else 0

            # 总体退款率超标
            if overall_refund_rate >= self.REFUND_RATE_HIGH:
                alerts.append({
                    "预警类型": "退款风险",
                    "严重程度": "高",
                    "标题": f"整体退款率高达{overall_refund_rate:.1%}",
                    "详情": (f"总销售额 {total_sales:,.2f} 元，总退款 {total_refund:,.2f} 元，"
                            f"退款率 {overall_refund_rate:.1%}，超过高危阈值 {self.REFUND_RATE_HIGH:.0%}"),
                    "建议措施": "紧急排查退款原因，联系售后团队，分析产品质量、物流及描述一致性问题",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
            elif overall_refund_rate >= self.REFUND_RATE_MEDIUM:
                alerts.append({
                    "预警类型": "退款风险",
                    "严重程度": "中",
                    "标题": f"整体退款率偏高{overall_refund_rate:.1%}",
                    "详情": (f"总销售额 {total_sales:,.2f} 元，总退款 {total_refund:,.2f} 元，"
                            f"退款率 {overall_refund_rate:.1%}，超过中危阈值 {self.REFUND_RATE_MEDIUM:.0%}"),
                    "建议措施": "关注退款趋势，分析TOP退款商品，提前介入质量管控",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

            # 按平台分析退款率
            try:
                if "平台" in df.columns:
                    platform_refund = df.groupby("平台").agg(
                        销售额=("订单金额", "sum"),
                        退款额=("退款金额", "sum"),
                    ).reset_index()
                    platform_refund["退款率"] = (
                        platform_refund["退款额"] / platform_refund["销售额"]
                    ).fillna(0)

                    high_refund_platforms = platform_refund[
                        platform_refund["退款率"] >= self.REFUND_RATE_HIGH
                    ]

                    for _, row in high_refund_platforms.iterrows():
                        if row["销售额"] > 0:
                            alerts.append({
                                "预警类型": "退款风险",
                                "严重程度": "高",
                                "标题": f"平台[{row['平台']}]退款率异常",
                                "详情": (f"平台 {row['平台']} 销售额 {row['销售额']:,.2f} 元，"
                                        f"退款 {row['退款额']:,.2f} 元，退款率 {row['退款率']:.1%}"),
                                "建议措施": f"重点关注 {row['平台']} 平台售后情况，排查是否存在平台政策变化或恶意退款",
                                "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            })
            except Exception as e:
                print(f"[退款风险] 平台维度分析错误: {e}")

            # 退款率上升趋势（近7天 vs 前7天）
            try:
                if "订单时间" in df.columns:
                    df_time = self._prepare_time_series_df()
                    if not df_time.empty:
                        latest_date = df_time["订单时间"].dt.date.max()
                        last_7_start = latest_date - timedelta(days=6)
                        prev_7_start = latest_date - timedelta(days=13)
                        prev_7_end = latest_date - timedelta(days=7)

                        last_7_sales = df_time[
                            (df_time["订单时间"].dt.date >= last_7_start) &
                            (df_time["订单时间"].dt.date <= latest_date)
                        ]["订单金额"].sum()
                        last_7_refund = df_time[
                            (df_time["订单时间"].dt.date >= last_7_start) &
                            (df_time["订单时间"].dt.date <= latest_date)
                        ]["退款金额"].sum()

                        prev_7_sales = df_time[
                            (df_time["订单时间"].dt.date >= prev_7_start) &
                            (df_time["订单时间"].dt.date <= prev_7_end)
                        ]["订单金额"].sum()
                        prev_7_refund = df_time[
                            (df_time["订单时间"].dt.date >= prev_7_start) &
                            (df_time["订单时间"].dt.date <= prev_7_end)
                        ]["退款金额"].sum()

                        last_7_rate = last_7_refund / last_7_sales if last_7_sales > 0 else 0
                        prev_7_rate = prev_7_refund / prev_7_sales if prev_7_sales > 0 else 0

                        if prev_7_rate > 0 and last_7_rate > prev_7_rate:
                            rise_pct = (last_7_rate - prev_7_rate) / prev_7_rate
                            if rise_pct >= self.REFUND_RISE_THRESHOLD:
                                severity = "高" if rise_pct >= 1.0 else "中"
                                alerts.append({
                                    "预警类型": "退款风险",
                                    "严重程度": severity,
                                    "标题": f"退款率近7天上升{rise_pct:.1%}",
                                    "详情": (f"近7天退款率 {last_7_rate:.1%}，"
                                            f"前7天退款率 {prev_7_rate:.1%}，环比上升 {rise_pct:.1%}"),
                                    "建议措施": "近期退款率快速上升，立即调查原因，检查是否有批量质量问题或物流异常",
                                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                                })
            except Exception as e:
                print(f"[退款风险] 趋势分析错误: {e}")

            return alerts

        except Exception as e:
            print(f"[退款风险] 检测异常: {e}")
            return []

    # ==================== 平台集中度检测 ====================

    def _check_platform_concentration(self) -> List[Dict]:
        """
        检测平台集中度风险（单一平台占比过高）

        Returns:
            预警列表
        """
        alerts = []
        try:
            if not self._validate_columns(["平台", "订单金额"]):
                return alerts

            df = self.df.copy()
            total_sales = df["订单金额"].sum()

            if total_sales <= 0:
                return alerts

            platform_sales = df.groupby("平台")["订单金额"].sum().reset_index()
            platform_sales.columns = ["平台", "销售额"]
            platform_sales["占比"] = platform_sales["销售额"] / total_sales
            platform_sales = platform_sales.sort_values("占比", ascending=False).reset_index(drop=True)

            if platform_sales.empty:
                return alerts

            top_platform = platform_sales.iloc[0]
            top_ratio = top_platform["占比"]
            platform_count = len(platform_sales)

            # 单平台占比过高
            if top_ratio >= self.PLATFORM_CONCENTRATION_HIGH:
                alerts.append({
                    "预警类型": "平台集中度",
                    "严重程度": "高",
                    "标题": f"平台集中度过高：{top_platform['平台']}占比{top_ratio:.1%}",
                    "详情": (f"当前仅 {platform_count} 个平台有销售数据，"
                            f"{top_platform['平台']} 平台销售额 {top_platform['销售额']:,.2f} 元，"
                            f"占总销售额的 {top_ratio:.1%}，远超高危阈值 {self.PLATFORM_CONCENTRATION_HIGH:.0%}"),
                    "建议措施": "高度依赖单一平台风险极大，建议加速拓展新平台，分散经营风险",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })
            elif top_ratio >= self.PLATFORM_CONCENTRATION_MEDIUM:
                alerts.append({
                    "预警类型": "平台集中度",
                    "严重程度": "中",
                    "标题": f"平台集中度偏高：{top_platform['平台']}占比{top_ratio:.1%}",
                    "详情": (f"{top_platform['平台']} 平台销售额 {top_platform['销售额']:,.2f} 元，"
                            f"占总销售额的 {top_ratio:.1%}，超过中危阈值 {self.PLATFORM_CONCENTRATION_MEDIUM:.0%}"),
                    "建议措施": "适当拓展其他销售渠道，降低对单一平台的依赖度",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

            # 平台数量过少
            if platform_count <= 1:
                alerts.append({
                    "预警类型": "平台集中度",
                    "严重程度": "高",
                    "标题": "平台数量单一，风险极高",
                    "详情": "当前仅在1个平台有销售记录，完全依赖单一渠道，抗风险能力极弱",
                    "建议措施": "立即启动多平台布局战略，优先入驻2-3个主流跨境平台",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

            return alerts

        except Exception as e:
            print(f"[平台集中度] 检测异常: {e}")
            return []

    # ==================== 库存风险检测 ====================

    def _check_inventory_risk(self) -> List[Dict]:
        """
        检测库存风险（SKU销量骤降等）

        Returns:
            预警列表
        """
        alerts = []
        try:
            if not self._validate_columns(["SKU", "数量", "订单时间"]):
                return alerts

            df = self._prepare_time_series_df()
            if df.empty:
                return alerts

            latest_date = df["订单时间"].dt.date.max()

            # 计算各SKU近7天和前7天销量
            last_7_start = latest_date - timedelta(days=6)
            prev_7_start = latest_date - timedelta(days=13)
            prev_7_end = latest_date - timedelta(days=7)

            last_7_df = df[(df["订单时间"].dt.date >= last_7_start) & (df["订单时间"].dt.date <= latest_date)]
            prev_7_df = df[(df["订单时间"].dt.date >= prev_7_start) & (df["订单时间"].dt.date <= prev_7_end)]

            last_7_sku = last_7_df.groupby("SKU")["数量"].sum().reset_index()
            last_7_sku.columns = ["SKU", "近7天销量"]

            prev_7_sku = prev_7_df.groupby("SKU")["数量"].sum().reset_index()
            prev_7_sku.columns = ["SKU", "前7天销量"]

            # 合并数据
            sku_compare = pd.merge(prev_7_sku, last_7_sku, on="SKU", how="outer").fillna(0)

            if sku_compare.empty:
                return alerts

            sku_compare["销量变化率"] = sku_compare.apply(
                lambda r: (r["近7天销量"] - r["前7天销量"]) / r["前7天销量"]
                if r["前7天销量"] > 0 else (0 if r["近7天销量"] == 0 else 1.0),
                axis=1
            )

            # 筛选销量骤降的SKU（前7天有销量且近7天下降超过阈值）
            drop_skus = sku_compare[
                (sku_compare["前7天销量"] >= 5) &  # 排除基数太小的
                (sku_compare["销量变化率"] <= -self.SALES_DROP_THRESHOLD)
            ].sort_values("销量变化率")

            if not drop_skus.empty:
                top_drops = drop_skus.head(5)
                drop_count = len(drop_skus)

                severity = "高" if drop_count >= 3 else "中"
                sku_list = "、".join(top_drops["SKU"].tolist())

                details = (f"共有 {drop_count} 个SKU销量骤降超过 {self.SALES_DROP_THRESHOLD:.0%}。"
                           f"降幅最大的SKU：{sku_list}。")

                for _, row in top_drops.iterrows():
                    details += f"\n  - {row['SKU']}: 前7天{int(row['前7天销量'])}件 → 近7天{int(row['近7天销量'])}件，下降{abs(row['销量变化率']):.1%}"

                alerts.append({
                    "预警类型": "库存风险",
                    "严重程度": severity,
                    "标题": f"{drop_count}个SKU销量骤降",
                    "详情": details,
                    "建议措施": "核查销量下降SKU的库存状态、排名变化及竞品情况，评估是否需要清库存或调整定价",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                })

            # 检测滞销SKU（近30天无销量但之前有）
            try:
                last_30_start = latest_date - timedelta(days=29)
                prev_30_60_start = latest_date - timedelta(days=59)
                prev_30_60_end = latest_date - timedelta(days=30)

                last_30_skus = set(df[df["订单时间"].dt.date >= last_30_start]["SKU"].unique())
                prev_30_60_skus = set(df[
                    (df["订单时间"].dt.date >= prev_30_60_start) &
                    (df["订单时间"].dt.date <= prev_30_60_end)
                ]["SKU"].unique())

                dead_skus = prev_30_60_skus - last_30_skus
                if len(dead_skus) >= 3:
                    dead_sku_list = "、".join(list(dead_skus)[:5])
                    alerts.append({
                        "预警类型": "库存风险",
                        "严重程度": "低",
                        "标题": f"{len(dead_skus)}个SKU近30天无销量",
                        "详情": (f"以下SKU前30天有销售但近30天无销量，可能存在滞销风险："
                                f"{dead_sku_list}{'等' if len(dead_skus) > 5 else ''}"),
                        "建议措施": "评估滞销SKU库存情况，考虑促销清仓或下架处理，避免长期占压资金",
                        "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    })
            except Exception as e:
                print(f"[库存风险] 滞销SKU检测错误: {e}")

            return alerts

        except Exception as e:
            print(f"[库存风险] 检测异常: {e}")
            return []

    # ==================== 现金流预警 ====================

    def _check_cashflow_alerts(self) -> List[Dict]:
        """
        检测现金流预警（账期过长、到账延迟等）

        Returns:
            预警列表
        """
        alerts = []
        try:
            if not self._validate_columns(["订单时间", "实际到账", "订单金额", "交易状态"]):
                return alerts

            df = self._prepare_time_series_df()
            if df.empty:
                return alerts

            latest_date = df["订单时间"].dt.date.max()

            # ---- 检测到账延迟：已完成订单但实际到账为0 ----
            try:
                if "交易状态" in df.columns:
                    # 找出已完成/已发货但实际到账为0的订单
                    completed_statuses = ["已完成", "完成", "已发货", "success", "completed", "shipped"]
                    completed_mask = df["交易状态"].astype(str).str.lower().isin(
                        [s.lower() for s in completed_statuses]
                    )
                    # 实际到账为0或空
                    zero_payout_mask = (df["实际到账"].fillna(0) == 0)
                    # 订单金额>0
                    positive_amount_mask = df["订单金额"].fillna(0) > 0

                    delayed_orders = df[completed_mask & zero_payout_mask & positive_amount_mask]

                    if not delayed_orders.empty:
                        # 计算延迟天数
                        delayed_orders = delayed_orders.copy()
                        delayed_orders["延迟天数"] = (
                            pd.Timestamp(latest_date) - delayed_orders["订单时间"]
                        ).dt.days

                        long_delay = delayed_orders[delayed_orders["延迟天数"] >= self.CASHFLOW_DELAY_DAYS]

                        if not long_delay.empty:
                            delay_amount = long_delay["订单金额"].sum()
                            delay_count = len(long_delay)
                            max_delay = long_delay["延迟天数"].max()

                            alerts.append({
                                "预警类型": "现金流预警",
                                "严重程度": "高",
                                "标题": f"{delay_count}笔订单到账延迟超{self.CASHFLOW_DELAY_DAYS}天",
                                "详情": (f"共有 {delay_count} 笔已完成订单实际到账为0，"
                                        f"涉及金额 {delay_amount:,.2f} 元，"
                                        f"最长延迟 {max_delay} 天，超过阈值 {self.CASHFLOW_DELAY_DAYS} 天"),
                                "建议措施": "立即联系平台核查回款情况，排查是否存在账户冻结、结算异常等问题",
                                "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            })
            except Exception as e:
                print(f"[现金流] 到账延迟检测错误: {e}")

            # ---- 检测近期收入大幅波动 ----
            try:
                daily_income = df.groupby(df["订单时间"].dt.date)["实际到账"].sum().reset_index()
                daily_income.columns = ["日期", "实际到账"]
                daily_income = daily_income.sort_values("日期").reset_index(drop=True)

                if len(daily_income) >= 14:
                    # 近7天日均到账 vs 前7天日均到账
                    last_7_avg = daily_income.tail(7)["实际到账"].mean()
                    prev_7_avg = daily_income.iloc[-14:-7]["实际到账"].mean()

                    if prev_7_avg > 0:
                        change_rate = (last_7_avg - prev_7_avg) / prev_7_avg

                        if change_rate <= -0.30:  # 日均到账下降超过30%
                            alerts.append({
                                "预警类型": "现金流预警",
                                "严重程度": "中",
                                "标题": f"日均到账下降{abs(change_rate):.1%}",
                                "详情": (f"近7天日均实际到账 {last_7_avg:,.2f} 元，"
                                        f"前7天日均 {prev_7_avg:,.2f} 元，"
                                        f"环比下降 {abs(change_rate):.1%}"),
                                "建议措施": "关注现金流下降趋势，评估短期内资金压力，合理安排支出计划",
                                "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                            })
            except Exception as e:
                print(f"[现金流] 收入波动检测错误: {e}")

            # ---- 检测待结算金额（交易状态非完成的订单金额） ----
            try:
                if "交易状态" in df.columns:
                    pending_statuses = ["待结算", "处理中", "待确认", "pending", "processing", "on_hold"]
                    pending_mask = df["交易状态"].astype(str).str.lower().isin(
                        [s.lower() for s in pending_statuses]
                    )
                    pending_amount = df[pending_mask]["订单金额"].sum()
                    total_amount = df["订单金额"].sum()

                    if total_amount > 0 and pending_amount / total_amount > 0.20:
                        pending_ratio = pending_amount / total_amount
                        severity = "高" if pending_ratio > 0.40 else "中"
                        alerts.append({
                            "预警类型": "现金流预警",
                            "严重程度": severity,
                            "标题": f"待结算金额占比{pending_ratio:.1%}",
                            "详情": (f"待结算订单金额 {pending_amount:,.2f} 元，"
                                    f"占总订单金额的 {pending_ratio:.1%}，资金占用比例较高"),
                            "建议措施": "关注平台结算周期，如有必要可考虑提前提现服务以缓解资金压力",
                            "时间": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        })
            except Exception as e:
                print(f"[现金流] 待结算检测错误: {e}")

            return alerts

        except Exception as e:
            print(f"[现金流] 检测异常: {e}")
            return []

    # ==================== 辅助方法 ====================

    def _validate_columns(self, required_columns: List[str]) -> bool:
        """
        验证DataFrame是否包含必需的列

        Args:
            required_columns: 必需列名列表

        Returns:
            True表示所有必需列都存在
        """
        try:
            if self.df is None or self.df.empty:
                return False

            missing = [col for col in required_columns if col not in self.df.columns]
            if missing:
                print(f"[预警系统] 缺少必要列: {missing}")
                return False
            return True
        except Exception as e:
            print(f"[预警系统] 列验证异常: {e}")
            return False

    def _prepare_time_series_df(self) -> pd.DataFrame:
        """
        准备时间序列数据，确保订单时间为datetime类型

        Returns:
            处理后的DataFrame，出错返回空DataFrame
        """
        try:
            if self.df is None or self.df.empty:
                return pd.DataFrame()

            df = self.df.copy()

            if "订单时间" not in df.columns:
                return pd.DataFrame()

            # 转换为datetime
            df["订单时间"] = pd.to_datetime(df["订单时间"], errors="coerce")

            # 去除时间为空的行
            df = df.dropna(subset=["订单时间"])

            if df.empty:
                return pd.DataFrame()

            return df

        except Exception as e:
            print(f"[预警系统] 时间序列预处理异常: {e}")
            return pd.DataFrame()
