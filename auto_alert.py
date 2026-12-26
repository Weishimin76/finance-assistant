# -*- coding: utf-8 -*-
"""
<<<<<<< HEAD
跨境电商财务智能体 - 自动化预警模块
纯Python/pandas实现，不依赖外部API
核心类：AutoAlertSystem
=======
自动化预警系统 - 汇率波动、利润下滑、税务到期提醒
>>>>>>> 2cfa2d366e0b90b52fcc7aca9cd5cabe6420670e
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
<<<<<<< HEAD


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
=======
import json
import os


class AutoAlertSystem:
    """自动化预警引擎"""

    def __init__(self, user_id: int = None):
        self.user_id = user_id
        self.alert_history = []
        self.alert_config = self._load_config()

    def _load_config(self) -> Dict:
        """加载预警配置"""
        default_config = {
            "汇率预警": {
                "enabled": True,
                "threshold": 2.0,  # 汇率波动超过2%预警
                "currencies": ["USD", "EUR", "GBP", "JPY"]
            },
            "利润预警": {
                "enabled": True,
                "threshold": -10.0,  # 利润下降超过10%预警
                "period": 7  # 对比7天数据
            },
            "税务预警": {
                "enabled": True,
                "vat_deadline": 15,  # VAT申报截止日（每月15日）
                "advance_days": 3  # 提前3天提醒
            },
            "异常订单预警": {
                "enabled": True,
                "threshold": 5  # 单日异常订单超过5笔预警
            },
            "库存预警": {
                "enabled": True,
                "low_stock_threshold": 10  # 库存低于10预警
            }
        }
        return default_config

    def check_all_alerts(self, df: pd.DataFrame = None, exchange_rates: Dict = None) -> List[Dict]:
        """检查所有预警"""
        alerts = []

        # 1. 汇率波动预警
        if self.alert_config["汇率预警"]["enabled"] and exchange_rates:
            rate_alerts = self._check_exchange_rate_alerts(exchange_rates)
            alerts.extend(rate_alerts)

        # 2. 利润下滑预警
        if self.alert_config["利润预警"]["enabled"] and df is not None and len(df) > 0:
            profit_alerts = self._check_profit_decline(df)
            alerts.extend(profit_alerts)

        # 3. 税务到期预警
        if self.alert_config["税务预警"]["enabled"]:
            tax_alerts = self._check_tax_deadlines()
            alerts.extend(tax_alerts)

        # 4. 异常订单预警
        if self.alert_config["异常订单预警"]["enabled"] and df is not None:
            anomaly_alerts = self._check_anomaly_orders(df)
            alerts.extend(anomaly_alerts)

        # 5. 库存预警
        if self.alert_config["库存预警"]["enabled"] and df is not None:
            stock_alerts = self._check_low_stock(df)
            alerts.extend(stock_alerts)

        # 保存预警历史
        self.alert_history.extend(alerts)

        return sorted(alerts, key=lambda x: {"紧急": 0, "高": 1, "中": 2, "低": 3}.get(x["级别"], 4))

    def _check_exchange_rate_alerts(self, current_rates: Dict) -> List[Dict]:
        """检查汇率波动"""
        alerts = []
        threshold = self.alert_config["汇率预警"]["threshold"]

        # 模拟历史汇率（实际应从数据库或API获取）
        # 这里使用简单的基准汇率进行比较
        base_rates = {
            "USD": 7.2,
            "EUR": 7.8,
            "GBP": 9.1,
            "JPY": 0.048
        }

        for currency, rate in current_rates.items():
            if currency in base_rates:
                base_rate = base_rates[currency]
                change_pct = abs((rate - base_rate) / base_rate) * 100

                if change_pct > threshold:
                    direction = "升值" if rate > base_rate else "贬值"
                    alerts.append({
                        "类型": "汇率波动",
                        "级别": "高" if change_pct > 5 else "中",
                        "货币": currency,
                        "当前汇率": f"{rate:.4f}",
                        "基准汇率": f"{base_rate:.4f}",
                        "波动幅度": f"{change_pct:.2f}%",
                        "方向": direction,
                        "建议": f"{currency}{direction}{change_pct:.1f}%，建议{'尽快结汇' if direction == '升值' else '暂缓结汇'}",
                        "时间": datetime.now().strftime("%Y-%m-%d %H:%M")
                    })

        return alerts

    def _check_profit_decline(self, df: pd.DataFrame) -> List[Dict]:
        """检查利润下滑"""
        alerts = []
        threshold = self.alert_config["利润预警"]["threshold"]
        period = self.alert_config["利润预警"]["period"]

        if '日期' not in df.columns or '实际到账' not in df.columns:
            return alerts

        df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
        df = df.dropna(subset=['日期'])

        if len(df) < period * 2:
            return alerts

        # 按日期分组计算日利润
        daily_profit = df.groupby(df['日期'].dt.date)['实际到账'].sum().sort_index()

        if len(daily_profit) < period * 2:
            return alerts

        # 对比最近period天和前period天
        recent_profit = daily_profit.tail(period).sum()
        previous_profit = daily_profit.tail(period * 2).head(period).sum()

        if previous_profit > 0:
            decline_pct = (recent_profit - previous_profit) / previous_profit * 100

            if decline_pct < threshold:
                alerts.append({
                    "类型": "利润下滑",
                    "级别": "紧急" if decline_pct < -20 else "高",
                    "最近利润": f"{recent_profit:.2f}",
                    "上期利润": f"{previous_profit:.2f}",
                    "下滑幅度": f"{decline_pct:.1f}%",
                    "对比周期": f"最近{period}天 vs 前{period}天",
                    "建议": "立即分析利润下滑原因，检查费用结构和定价策略",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M")
                })

        return alerts

    def _check_tax_deadlines(self) -> List[Dict]:
        """检查税务到期"""
        alerts = []
        config = self.alert_config["税务预警"]
        vat_deadline = config["vat_deadline"]
        advance_days = config["advance_days"]

        today = datetime.now()

        # VAT申报提醒
        next_vat_date = datetime(today.year, today.month, vat_deadline)
        if today.day > vat_deadline:
            # 本月已过，计算下月
            if today.month == 12:
                next_vat_date = datetime(today.year + 1, 1, vat_deadline)
            else:
                next_vat_date = datetime(today.year, today.month + 1, vat_deadline)

        days_until_vat = (next_vat_date - today).days

        if days_until_vat <= advance_days:
            alerts.append({
                "类型": "税务到期",
                "级别": "高" if days_until_vat <= 1 else "中",
                "税种": "VAT增值税",
                "截止日期": next_vat_date.strftime("%Y-%m-%d"),
                "剩余天数": days_until_vat,
                "建议": f"VAT申报即将到期，请准备相关材料，剩余{days_until_vat}天",
                "时间": today.strftime("%Y-%m-%d %H:%M")
            })

        # 季度税务提醒
        if today.month in [1, 4, 7, 10] and today.day <= 15:
            alerts.append({
                "类型": "税务到期",
                "级别": "中",
                "税种": "季度所得税",
                "截止日期": datetime(today.year, today.month, 15).strftime("%Y-%m-%d"),
                "剩余天数": 15 - today.day,
                "建议": "季度所得税申报期，请准备财务报表",
                "时间": today.strftime("%Y-%m-%d %H:%M")
            })

        return alerts

    def _check_anomaly_orders(self, df: pd.DataFrame) -> List[Dict]:
        """检查异常订单"""
        alerts = []
        threshold = self.alert_config["异常订单预警"]["threshold"]

        if '日期' not in df.columns:
            return alerts

        df['日期'] = pd.to_datetime(df['日期'], errors='coerce')
        today = datetime.now().date()
        today_orders = df[df['日期'].dt.date == today]

        # 检查高退款订单
        if '退款金额' in today_orders.columns and '订单金额' in today_orders.columns:
            high_refund = today_orders[today_orders['退款金额'] / today_orders['订单金额'].clip(lower=0.01) > 0.5]
            if len(high_refund) > threshold:
                alerts.append({
                    "类型": "异常订单",
                    "级别": "高",
                    "异常类型": "高退款率",
                    "今日异常数": len(high_refund),
                    "涉及金额": f"{high_refund['订单金额'].sum():.2f}",
                    "建议": "今日高退款订单异常增多，请检查产品质量或物流问题",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M")
                })

        # 检查负利润订单
        if '实际到账' in today_orders.columns:
            negative_profit = today_orders[today_orders['实际到账'] < 0]
            if len(negative_profit) > threshold:
                alerts.append({
                    "类型": "异常订单",
                    "级别": "紧急",
                    "异常类型": "亏损订单",
                    "今日异常数": len(negative_profit),
                    "涉及金额": f"{negative_profit['订单金额'].sum():.2f}",
                    "建议": "今日出现多笔亏损订单，请立即检查定价和成本结构",
                    "时间": datetime.now().strftime("%Y-%m-%d %H:%M")
                })

        return alerts

    def _check_low_stock(self, df: pd.DataFrame) -> List[Dict]:
        """检查低库存"""
        alerts = []
        threshold = self.alert_config["库存预警"]["low_stock_threshold"]

        if '库存' not in df.columns or 'SKU' not in df.columns:
            return alerts

        # 获取最新库存数据
        latest_stock = df.groupby('SKU')['库存'].last().reset_index()
        low_stock = latest_stock[latest_stock['库存'] <= threshold]

        for _, item in low_stock.iterrows():
            alerts.append({
                "类型": "库存预警",
                "级别": "中" if item['库存'] > 0 else "高",
                "SKU": item['SKU'],
                "当前库存": int(item['库存']),
                "建议": f"{'库存告急，请立即补货' if item['库存'] <= 0 else '库存偏低，建议安排补货'}",
                "时间": datetime.now().strftime("%Y-%m-%d %H:%M")
            })

        return alerts

    def get_alert_summary(self) -> Dict:
        """获取预警摘要"""
        if not self.alert_history:
            return {
                "状态": "正常",
                "待处理预警": 0,
                "最近预警": None
            }

        recent_alerts = [a for a in self.alert_history
                        if datetime.strptime(a["时间"], "%Y-%m-%d %H:%M") > datetime.now() - timedelta(days=7)]

        urgent_count = sum(1 for a in recent_alerts if a["级别"] in ["紧急", "高"])

        return {
            "状态": "有预警" if urgent_count > 0 else "正常",
            "待处理预警": len(recent_alerts),
            "紧急预警": urgent_count,
            "最近预警": recent_alerts[-1] if recent_alerts else None,
            "预警类型分布": self._get_alert_type_distribution(recent_alerts)
        }

    def _get_alert_type_distribution(self, alerts: List[Dict]) -> Dict:
        """获取预警类型分布"""
        distribution = {}
        for alert in alerts:
            alert_type = alert.get("类型", "其他")
            distribution[alert_type] = distribution.get(alert_type, 0) + 1
        return distribution

    def update_config(self, alert_type: str, config: Dict):
        """更新预警配置"""
        if alert_type in self.alert_config:
            self.alert_config[alert_type].update(config)
            return True
        return False

    def export_alerts(self, format: str = "json") -> str:
        """导出预警记录"""
        if format == "json":
            return json.dumps(self.alert_history, ensure_ascii=False, indent=2)
        elif format == "csv":
            if not self.alert_history:
                return "类型,级别,时间,建议\n"
            df = pd.DataFrame(self.alert_history)
            return df.to_csv(index=False)
        else:
            return "不支持的格式"
>>>>>>> 2cfa2d366e0b90b52fcc7aca9cd5cabe6420670e
