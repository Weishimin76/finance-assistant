# -*- coding: utf-8 -*-
"""
<<<<<<< HEAD
跨境财务预测与模拟引擎模块 - Forecast Engine Module

基于经典统计方法的财务预测与模拟引擎，不依赖外部API。
支持销量预测、利润模拟、汇率对冲分析和单因素敏感性分析。

核心方法：
- 简单移动平均 (Simple Moving Average)
- 加权移动平均 (Weighted Moving Average)
- 单因素敏感性分析
- 多情景模拟

数据列（中文）：
订单号、平台、商品名称、SKU、数量、订单金额、佣金、手续费、
运费、实际到账、退款金额、交易状态、币种、订单时间
"""

import warnings
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


# ============================================================================
# 常量定义
# ============================================================================

# 标准列名列表
STANDARD_COLUMNS = [
    "订单号", "平台", "商品名称", "SKU", "数量", "订单金额",
    "佣金", "手续费", "运费", "实际到账", "退款金额", "交易状态",
    "币种", "订单时间",
]

# 默认预测天数
DEFAULT_FORECAST_DAYS = 30

# 默认加权移动平均窗口
WMA_WINDOW = 7

# 简单移动平均窗口
SMA_WINDOW = 14

# 置信区间默认置信度（标准差倍数）
CONFIDENCE_Z_SCORE = 1.96  # 95% 置信度

# 默认利润模拟参数
DEFAULT_SIMULATION_PARAMS = {
    "佣金率变化": 0.0,       # 佣金率变化百分比（如 0.05 表示增加5%）
    "退款率变化": 0.0,       # 退款率变化百分比
    "汇率波动": 0.0,         # 汇率波动百分比
    "价格调整": 0.0,         # 价格调整百分比
}

# 默认汇率
DEFAULT_EXCHANGE_RATES = {
    "USD": 7.20,
    "EUR": 7.80,
    "GBP": 9.10,
    "JPY": 0.048,
    "CNY": 1.0,
}

# What-If 分析预设场景
WHAT_IF_SCENARIOS = {
    "price_up": {"因素": "售价", "变动幅度": 0.10, "描述": "售价上涨10%"},
    "price_down": {"因素": "售价", "变动幅度": -0.10, "描述": "售价下降10%"},
    "commission_up": {"因素": "佣金率", "变动幅度": 0.05, "描述": "佣金率上升5个百分点"},
    "refund_up": {"因素": "退款率", "变动幅度": 0.03, "描述": "退款率上升3个百分点"},
    "fx_up": {"因素": "汇率", "变动幅度": 0.05, "描述": "外币升值5%"},
    "fx_down": {"因素": "汇率", "变动幅度": -0.05, "描述": "外币贬值5%"},
    "shipping_up": {"因素": "运费", "变动幅度": 0.15, "描述": "运费上涨15%"},
    "volume_up": {"因素": "销量", "变动幅度": 0.20, "描述": "销量增长20%"},
    "volume_down": {"因素": "销量", "变动幅度": -0.20, "描述": "销量下降20%"},
}


# ============================================================================
# 核心类
# ============================================================================

class ForecastEngine:
    """
    跨境财务预测与模拟引擎

    基于经典统计方法（SMA、WMA等）实现销量预测、利润模拟、
    汇率对冲分析和单因素敏感性分析。

    所有方法均内置异常处理，在数据异常时返回合理的默认值而非崩溃。
    """

    def __init__(self, df: Optional[pd.DataFrame] = None):
        """
        初始化预测引擎

        Args:
            df: 订单数据DataFrame，列为中文标准列名。
                可为空，此时所有方法返回默认空结果。
        """
        self.df = df
        self._validate_dataframe()

    def _validate_dataframe(self) -> bool:
        """
        验证DataFrame是否有效且包含必要的列

        Returns:
            bool: 数据是否有效
        """
        try:
            if self.df is None or self.df.empty:
                return False
            if not isinstance(self.df, pd.DataFrame):
                return False
            # 检查是否有至少一些关键列
            key_columns = ["订单金额", "数量"]
            has_any_key = any(col in self.df.columns for col in key_columns)
            return has_any_key
        except Exception:
            return False

    def _get_daily_sales(self) -> pd.DataFrame:
        """
        从原始数据中提取每日销量和金额数据

        Returns:
            pd.DataFrame: 包含日期、销量、销售额的DataFrame
        """
        try:
            if not self._validate_dataframe():
                return pd.DataFrame(columns=["日期", "销量", "销售额"])

            df = self.df.copy()

            # 确定时间列
            date_col = None
            for col in ["订单时间", "交易日期", "交易时间", "日期"]:
                if col in df.columns:
                    date_col = col
                    break

            if date_col is None:
                return pd.DataFrame(columns=["日期", "销量", "销售额"])

            # 转换日期
            df["_日期"] = pd.to_datetime(df[date_col], errors="coerce").dt.date
            df = df.dropna(subset=["_日期"])

            if df.empty:
                return pd.DataFrame(columns=["日期", "销量", "销售额"])

            # 确定数量列
            qty_col = "数量" if "数量" in df.columns else None
            amt_col = "订单金额" if "订单金额" in df.columns else None

            # 按日期聚合
            daily = df.groupby("_日期").agg(
                销量=pd.NamedAgg(column=qty_col, aggfunc="sum") if qty_col else 0,
                销售额=pd.NamedAgg(column=amt_col, aggfunc="sum") if amt_col else 0,
            ).reset_index()

            daily = daily.rename(columns={"_日期": "日期"})
            daily = daily.sort_values("日期").reset_index(drop=True)

            return daily

        except Exception:
            return pd.DataFrame(columns=["日期", "销量", "销售额"])

    def _simple_moving_average(self, data: List[float], window: int = SMA_WINDOW) -> List[float]:
        """
        简单移动平均 (SMA)

        Args:
            data: 历史数据列表
            window: 移动窗口大小

        Returns:
            List[float]: 移动平均值序列
        """
        try:
            if not data or len(data) == 0:
                return []
            if window <= 0:
                return list(data)

            result = []
            for i in range(len(data)):
                start = max(0, i - window + 1)
                window_data = data[start:i + 1]
                result.append(sum(window_data) / len(window_data))
            return result
        except Exception:
            return list(data) if data else []

    def _weighted_moving_average(self, data: List[float], window: int = WMA_WINDOW) -> List[float]:
        """
        加权移动平均 (WMA) - 近期数据权重更高

        权重为线性递减：窗口内第n天（最近）权重为n，第1天权重为1

        Args:
            data: 历史数据列表
            window: 移动窗口大小

        Returns:
            List[float]: 加权移动平均值序列
        """
        try:
            if not data or len(data) == 0:
                return []
            if window <= 0:
                return list(data)

            result = []
            for i in range(len(data)):
                start = max(0, i - window + 1)
                window_data = data[start:i + 1]
                n = len(window_data)
                weights = list(range(1, n + 1))  # 权重 1, 2, ..., n
                total_weight = sum(weights)
                weighted_sum = sum(w * v for w, v in zip(weights, window_data))
                result.append(weighted_sum / total_weight if total_weight > 0 else 0)
            return result
        except Exception:
            return list(data) if data else []

    def _calculate_confidence_interval(
        self,
        historical_data: List[float],
        forecast_values: List[float],
        z_score: float = CONFIDENCE_Z_SCORE,
    ) -> Tuple[List[float], List[float]]:
        """
        计算预测值的置信区间上下限

        Args:
            historical_data: 历史数据
            forecast_values: 预测值列表
            z_score: 置信度对应的z分数（1.96为95%置信度）

        Returns:
            Tuple[List[float], List[float]]: (置信下限列表, 置信上限列表)
        """
        try:
            if not historical_data or not forecast_values:
                return [], []

            # 计算历史数据的标准差
            std = np.std(historical_data) if len(historical_data) > 1 else 0

            # 预测期越长，不确定性越大（标准差随时间递增）
            lower = []
            upper = []
            for i, val in enumerate(forecast_values):
                # 不确定性随预测天数增加（根号法则）
                expansion_factor = np.sqrt(1 + i / max(len(historical_data), 1))
                margin = z_score * std * expansion_factor
                lower.append(max(0, val - margin))
                upper.append(val + margin)

            return lower, upper
        except Exception:
            return list(forecast_values), list(forecast_values)

    # ========================================================================
    # 方法1: 销量预测
    # ========================================================================

    def sales_forecast(
        self,
        days: int = DEFAULT_FORECAST_DAYS,
        method: str = "weighted",
    ) -> Dict[str, Any]:
        """
        销量预测

        基于历史销售数据，使用移动平均方法预测未来销量和销售额。

        Args:
            days: 预测天数，默认30天
            method: 预测方法
                - 'weighted': 加权移动平均（默认，近期数据权重更高）
                - 'simple': 简单移动平均

        Returns:
            Dict: 预测结果，包含：
                - 预测日期列表: List[str]
                - 预测销量列表: List[float]
                - 预测金额列表: List[float]
                - 置信区间下限: List[float]
                - 置信区间上限: List[float]
                - 方法说明: str
        """
        try:
            # 默认空结果
            empty_result = {
                "预测日期列表": [],
                "预测销量列表": [],
                "预测金额列表": [],
                "置信区间下限": [],
                "置信区间上限": [],
                "方法说明": "数据不足，无法进行预测",
            }

            if not self._validate_dataframe():
                return empty_result

            daily_sales = self._get_daily_sales()

            if daily_sales.empty or len(daily_sales) < 3:
                return empty_result

            # 提取历史数据
            dates = daily_sales["日期"].tolist()
            qty_history = daily_sales["销量"].tolist() if "销量" in daily_sales.columns else [0] * len(daily_sales)
            amt_history = daily_sales["销售额"].tolist() if "销售额" in daily_sales.columns else [0] * len(daily_sales)

            if len(qty_history) == 0 or len(amt_history) == 0:
                return empty_result

            # 选择预测方法
            window = WMA_WINDOW if method == "weighted" else SMA_WINDOW

            if method == "weighted":
                qty_trend = self._weighted_moving_average(qty_history, window)
                amt_trend = self._weighted_moving_average(amt_history, window)
                method_desc = f"加权移动平均法 (WMA)，窗口大小：{window}天，近期数据权重更高"
            else:
                qty_trend = self._simple_moving_average(qty_history, window)
                amt_trend = self._simple_moving_average(amt_history, window)
                method_desc = f"简单移动平均法 (SMA)，窗口大小：{window}天"

            # 获取最后一天的趋势值作为基准
            base_qty = qty_trend[-1] if qty_trend else 0
            base_amt = amt_trend[-1] if amt_trend else 0

            # 计算历史增长率（用于趋势外推）
            if len(qty_trend) >= 7:
                recent_avg = sum(qty_trend[-7:]) / 7
                older_avg = sum(qty_trend[-14:-7]) / 7 if len(qty_trend) >= 14 else recent_avg
                daily_growth_rate = (recent_avg - older_avg) / older_avg / 7 if older_avg > 0 else 0
            else:
                daily_growth_rate = 0

            # 限制增长率在合理范围内
            daily_growth_rate = max(-0.05, min(0.05, daily_growth_rate))

            # 生成预测日期
            last_date = dates[-1] if dates else datetime.now().date()
            forecast_dates = []
            forecast_qty = []
            forecast_amt = []

            for i in range(1, days + 1):
                forecast_date = last_date + timedelta(days=i)
                forecast_dates.append(forecast_date.strftime("%Y-%m-%d"))

                # 趋势外推：基准值 * (1 + 日增长率)^天数
                growth_factor = (1 + daily_growth_rate) ** i
                pred_qty = base_qty * growth_factor
                pred_amt = base_amt * growth_factor

                # 加入季节性因素（周末效应简化处理）
                weekday = forecast_date.weekday()
                if weekday >= 5:  # 周末
                    weekend_factor = 0.85  # 周末销量略低
                    pred_qty *= weekend_factor
                    pred_amt *= weekend_factor

                forecast_qty.append(round(pred_qty, 2))
                forecast_amt.append(round(pred_amt, 2))

            # 计算置信区间
            lower_qty, upper_qty = self._calculate_confidence_interval(qty_history, forecast_qty)
            lower_amt, upper_amt = self._calculate_confidence_interval(amt_history, forecast_amt)

            return {
                "预测日期列表": forecast_dates,
                "预测销量列表": forecast_qty,
                "预测金额列表": forecast_amt,
                "置信区间下限": [round(v, 2) for v in lower_amt],
                "置信区间上限": [round(v, 2) for v in upper_amt],
                "方法说明": method_desc + f"，预测天数：{days}天，置信度：95%",
            }

        except Exception as e:
            return {
                "预测日期列表": [],
                "预测销量列表": [],
                "预测金额列表": [],
                "置信区间下限": [],
                "置信区间上限": [],
                "方法说明": f"预测过程发生错误：{str(e)}",
            }

    # ========================================================================
    # 方法2: 利润模拟
    # ========================================================================

    def profit_simulation(self, params: Optional[Dict[str, float]] = None) -> Dict[str, Any]:
        """
        利润模拟

        支持调整佣金率、退款率、汇率、售价等参数，模拟对利润的影响。

        Args:
            params: 参数字典，可包含以下键（均为变化比例，如 0.05 表示增加5%）：
                - 佣金率变化: 佣金率变化百分比
                - 退款率变化: 退款率变化百分比
                - 汇率波动: 汇率波动百分比
                - 价格调整: 价格调整百分比
                如不提供则使用默认值（均为0，即无变化）

        Returns:
            Dict: 模拟结果，包含：
                - 基准利润: float
                - 模拟利润: float
                - 利润变化: float
                - 利润变化率: float
                - 各参数影响权重: Dict[str, float]
        """
        try:
            # 默认空结果
            empty_result = {
                "基准利润": 0.0,
                "模拟利润": 0.0,
                "利润变化": 0.0,
                "利润变化率": 0.0,
                "各参数影响权重": {},
            }

            if not self._validate_dataframe():
                return empty_result

            df = self.df.copy()

            # 合并默认参数
            sim_params = DEFAULT_SIMULATION_PARAMS.copy()
            if params:
                for key, value in params.items():
                    if key in sim_params:
                        sim_params[key] = float(value)

            # 提取关键数据列
            has_amount = "订单金额" in df.columns
            has_commission = "佣金" in df.columns
            has_fee = "手续费" in df.columns
            has_shipping = "运费" in df.columns
            has_refund = "退款金额" in df.columns
            has_actual = "实际到账" in df.columns

            if not has_amount:
                return empty_result

            # 计算基准利润
            total_revenue = pd.to_numeric(df["订单金额"], errors="coerce").fillna(0).sum()

            total_commission = 0.0
            if has_commission:
                total_commission = pd.to_numeric(df["佣金"], errors="coerce").fillna(0).sum()

            total_fee = 0.0
            if has_fee:
                total_fee = pd.to_numeric(df["手续费"], errors="coerce").fillna(0).sum()

            total_shipping = 0.0
            if has_shipping:
                total_shipping = pd.to_numeric(df["运费"], errors="coerce").fillna(0).sum()

            total_refund = 0.0
            if has_refund:
                total_refund = pd.to_numeric(df["退款金额"], errors="coerce").fillna(0).sum()

            # 基准利润 = 收入 - 佣金 - 手续费 - 运费 - 退款
            base_profit = total_revenue - total_commission - total_fee - total_shipping - total_refund

            # 计算各基准比率
            commission_rate = total_commission / total_revenue if total_revenue > 0 else 0.15
            fee_rate = total_fee / total_revenue if total_revenue > 0 else 0.02
            shipping_rate = total_shipping / total_revenue if total_revenue > 0 else 0.10
            refund_rate = total_refund / total_revenue if total_revenue > 0 else 0.05

            # 各参数单独影响（用于计算权重）
            impacts = {}

            # 1. 佣金率变化的影响
            new_commission_rate = commission_rate * (1 + sim_params["佣金率变化"])
            commission_impact = (commission_rate - new_commission_rate) * total_revenue
            impacts["佣金率变化"] = commission_impact

            # 2. 退款率变化的影响
            new_refund_rate = refund_rate * (1 + sim_params["退款率变化"]) if refund_rate > 0 else sim_params["退款率变化"]
            refund_impact = (refund_rate - new_refund_rate) * total_revenue
            impacts["退款率变化"] = refund_impact

            # 3. 汇率波动的影响（影响以本币计算的收入）
            fx_impact = total_revenue * sim_params["汇率波动"]
            impacts["汇率波动"] = fx_impact

            # 4. 价格调整的影响
            price_impact = total_revenue * sim_params["价格调整"]
            # 价格调整同时影响佣金（佣金按收入比例）
            price_commission_effect = -commission_rate * total_revenue * sim_params["价格调整"]
            impacts["价格调整"] = price_impact + price_commission_effect

            # 计算模拟利润
            # 调整后的收入
            sim_revenue = total_revenue * (1 + sim_params["价格调整"]) * (1 + sim_params["汇率波动"])
            # 调整后的佣金
            sim_commission = sim_revenue * new_commission_rate
            # 调整后的手续费（按收入比例）
            sim_fee = sim_revenue * fee_rate
            # 调整后的运费（不变，假设与销量相关而非价格）
            sim_shipping = total_shipping
            # 调整后的退款
            sim_refund = sim_revenue * new_refund_rate

            sim_profit = sim_revenue - sim_commission - sim_fee - sim_shipping - sim_refund

            profit_change = sim_profit - base_profit
            profit_change_rate = profit_change / base_profit if base_profit != 0 else 0

            # 计算各参数影响权重（绝对值占比）
            total_abs_impact = sum(abs(v) for v in impacts.values())
            if total_abs_impact > 0:
                weight_dict = {k: round(abs(v) / total_abs_impact, 4) for k, v in impacts.items()}
            else:
                weight_dict = {k: 0.0 for k in impacts}

            return {
                "基准利润": round(base_profit, 2),
                "模拟利润": round(sim_profit, 2),
                "利润变化": round(profit_change, 2),
                "利润变化率": round(profit_change_rate, 4),
                "各参数影响权重": weight_dict,
            }

        except Exception as e:
            return {
                "基准利润": 0.0,
                "模拟利润": 0.0,
                "利润变化": 0.0,
                "利润变化率": 0.0,
                "各参数影响权重": {},
            }

    # ========================================================================
    # 方法3: 汇率对冲分析
    # ========================================================================

    def exchange_rate_hedging(
        self,
        current_rates: Optional[Dict[str, float]] = None,
    ) -> Dict[str, Any]:
        """
        汇率对冲分析

        分析各币种的风险敞口，计算建议对冲比例，并提供三种情景分析。

        Args:
            current_rates: 当前汇率字典，如 {"USD": 7.20, "EUR": 7.80}
                如不提供则使用默认汇率

        Returns:
            Dict: 对冲分析结果，包含：
                - 风险敞口: Dict[str, Dict] 各币种敞口详情
                - 总风险敞口: float 折合本币总敞口
                - 建议对冲比例: float 建议对冲比例 (0-1)
                - 对冲成本估算: float 预估对冲成本
                - 情景分析: Dict 三种情景分析结果
        """
        try:
            # 默认空结果
            empty_result = {
                "风险敞口": {},
                "总风险敞口": 0.0,
                "建议对冲比例": 0.0,
                "对冲成本估算": 0.0,
                "情景分析": {
                    "乐观情景": {"汇率变动": "+3%", "利润影响": 0.0},
                    "中性情景": {"汇率变动": "0%", "利润影响": 0.0},
                    "悲观情景": {"汇率变动": "-5%", "利润影响": 0.0},
                },
            }

            if not self._validate_dataframe():
                return empty_result

            df = self.df.copy()

            # 使用提供的汇率或默认汇率
            rates = DEFAULT_EXCHANGE_RATES.copy()
            if current_rates:
                for currency, rate in current_rates.items():
                    rates[currency.upper()] = float(rate)

            # 确定金额列和币种列
            amount_col = "实际到账" if "实际到账" in df.columns else "订单金额"
            currency_col = "币种" if "币种" in df.columns else None

            if currency_col is None or amount_col not in df.columns:
                return empty_result

            # 计算各币种敞口
            df["_金额"] = pd.to_numeric(df[amount_col], errors="coerce").fillna(0)
            df["_币种"] = df[currency_col].astype(str).str.upper().str.strip()

            # 只统计未退款的有效交易
            if "交易状态" in df.columns:
                valid_statuses = ["已完成", "已发货", "已到账", "成功",
                                  "Completed", "Shipped", "Delivered", "Success"]
                df_valid = df[
                    df["交易状态"].astype(str).str.contains(
                        "|".join(valid_statuses), case=False, na=False
                    )
                ]
                if df_valid.empty:
                    df_valid = df
            else:
                df_valid = df

            if df_valid.empty:
                return empty_result

            # 按币种汇总
            currency_exposure = {}
            total_exposure_cny = 0.0

            grouped = df_valid.groupby("_币种")["_金额"].sum()

            for currency, amount in grouped.items():
                if amount <= 0:
                    continue
                rate = rates.get(currency, 1.0)
                amount_cny = amount * rate

                currency_exposure[currency] = {
                    "外币金额": round(amount, 2),
                    "汇率": round(rate, 4),
                    "折合人民币": round(amount_cny, 2),
                    "占比": 0.0,  # 后面统一计算
                }
                total_exposure_cny += amount_cny

            # 计算各币种占比
            if total_exposure_cny > 0:
                for currency in currency_exposure:
                    currency_exposure[currency]["占比"] = round(
                        currency_exposure[currency]["折合人民币"] / total_exposure_cny, 4
                    )

            # 计算建议对冲比例
            # 基于敞口集中度和币种波动性
            if total_exposure_cny <= 0:
                hedge_ratio = 0.0
            else:
                # 集中度越高，建议对冲比例越高
                max_share = max(
                    (v["占比"] for v in currency_exposure.values()), default=0
                )
                # 币种数量越少，建议对冲比例越高
                num_currencies = len(currency_exposure)
                diversification_factor = min(1.0, num_currencies / 3)

                # 建议对冲比例 = 0.3 ~ 0.8 之间
                hedge_ratio = 0.3 + (max_share * 0.4) - (diversification_factor * 0.1)
                hedge_ratio = max(0.3, min(0.8, hedge_ratio))

            # 对冲成本估算（按年率1.5%计算，按月摊销）
            # 远期结售汇/期权等对冲工具的成本
            annual_hedge_cost_rate = 0.015  # 年成本1.5%
            monthly_hedge_cost_rate = annual_hedge_cost_rate / 12
            hedge_cost = total_exposure_cny * hedge_ratio * monthly_hedge_cost_rate

            # 情景分析
            scenarios = {
                "乐观情景": {
                    "汇率变动": "+3%（外币升值）",
                    "利润影响": round(total_exposure_cny * 0.03, 2),
                    "说明": "外币对人民币升值3%，收入增加",
                },
                "中性情景": {
                    "汇率变动": "0%（汇率持平）",
                    "利润影响": 0.0,
                    "说明": "汇率保持稳定，无汇兑损益",
                },
                "悲观情景": {
                    "汇率变动": "-5%（外币贬值）",
                    "利润影响": round(total_exposure_cny * -0.05, 2),
                    "说明": "外币对人民币贬值5%，收入减少",
                },
            }

            return {
                "风险敞口": currency_exposure,
                "总风险敞口": round(total_exposure_cny, 2),
                "建议对冲比例": round(hedge_ratio, 4),
                "对冲成本估算": round(hedge_cost, 2),
                "情景分析": scenarios,
            }

        except Exception as e:
            return {
                "风险敞口": {},
                "总风险敞口": 0.0,
                "建议对冲比例": 0.0,
                "对冲成本估算": 0.0,
                "情景分析": {
                    "乐观情景": {"汇率变动": "+3%", "利润影响": 0.0, "说明": ""},
                    "中性情景": {"汇率变动": "0%", "利润影响": 0.0, "说明": ""},
                    "悲观情景": {"汇率变动": "-5%", "利润影响": 0.0, "说明": ""},
                },
            }

    # ========================================================================
    # 方法4: 单因素敏感性分析
    # ========================================================================

    def what_if_analysis(self, scenario: str = "price_up") -> Dict[str, Any]:
        """
        单因素敏感性分析（What-If 分析）

        分析单个因素变动对利润的影响，计算弹性系数。

        Args:
            scenario: 场景名称，可选值：
                - price_up: 售价上涨10%
                - price_down: 售价下降10%
                - commission_up: 佣金率上升5个百分点
                - refund_up: 退款率上升3个百分点
                - fx_up: 外币升值5%
                - fx_down: 外币贬值5%
                - shipping_up: 运费上涨15%
                - volume_up: 销量增长20%
                - volume_down: 销量下降20%

        Returns:
            Dict: 分析结果，包含：
                - 变动因素: str
                - 变动幅度: float
                - 基准利润: float
                - 变动后利润: float
                - 利润影响: float
                - 利润变化率: float
                - 弹性系数: float （利润变化率 / 因素变化率）
                - 场景描述: str
        """
        try:
            # 默认空结果
            empty_result = {
                "变动因素": "",
                "变动幅度": 0.0,
                "基准利润": 0.0,
                "变动后利润": 0.0,
                "利润影响": 0.0,
                "利润变化率": 0.0,
                "弹性系数": 0.0,
                "场景描述": "数据不足，无法进行敏感性分析",
            }

            if not self._validate_dataframe():
                return empty_result

            # 获取场景配置
            scenario_config = WHAT_IF_SCENARIOS.get(scenario)
            if scenario_config is None:
                scenario_config = WHAT_IF_SCENARIOS["price_up"]

            factor = scenario_config["因素"]
            change_pct = scenario_config["变动幅度"]
            description = scenario_config["描述"]

            df = self.df.copy()

            # 提取关键数据
            has_amount = "订单金额" in df.columns
            has_commission = "佣金" in df.columns
            has_fee = "手续费" in df.columns
            has_shipping = "运费" in df.columns
            has_refund = "退款金额" in df.columns
            has_qty = "数量" in df.columns

            if not has_amount:
                return empty_result

            total_revenue = pd.to_numeric(df["订单金额"], errors="coerce").fillna(0).sum()

            total_commission = 0.0
            if has_commission:
                total_commission = pd.to_numeric(df["佣金"], errors="coerce").fillna(0).sum()

            total_fee = 0.0
            if has_fee:
                total_fee = pd.to_numeric(df["手续费"], errors="coerce").fillna(0).sum()

            total_shipping = 0.0
            if has_shipping:
                total_shipping = pd.to_numeric(df["运费"], errors="coerce").fillna(0).sum()

            total_refund = 0.0
            if has_refund:
                total_refund = pd.to_numeric(df["退款金额"], errors="coerce").fillna(0).sum()

            total_qty = 0.0
            if has_qty:
                total_qty = pd.to_numeric(df["数量"], errors="coerce").fillna(0).sum()

            # 基准利润
            base_profit = total_revenue - total_commission - total_fee - total_shipping - total_refund

            # 各基准比率
            commission_rate = total_commission / total_revenue if total_revenue > 0 else 0.15
            fee_rate = total_fee / total_revenue if total_revenue > 0 else 0.02
            shipping_rate = total_shipping / total_revenue if total_revenue > 0 else 0.10
            refund_rate = total_refund / total_revenue if total_revenue > 0 else 0.05

            # 根据因素计算变动后的利润
            new_revenue = total_revenue
            new_commission = total_commission
            new_fee = total_fee
            new_shipping = total_shipping
            new_refund = total_refund

            # 因素变化率（用于弹性计算）
            factor_change_rate = change_pct

            if factor == "售价":
                # 售价变化 -> 收入变化，佣金同比例变化，手续费同比例变化
                new_revenue = total_revenue * (1 + change_pct)
                new_commission = new_revenue * commission_rate
                new_fee = new_revenue * fee_rate
                new_refund = new_revenue * refund_rate
                # 运费不变（按件计）

            elif factor == "佣金率":
                # 佣金率变化 -> 佣金变化（change_pct是绝对变化量，如0.05表示+5个点）
                new_commission_rate = commission_rate + change_pct
                new_commission = total_revenue * new_commission_rate
                # 计算因素的相对变化率
                factor_change_rate = change_pct / commission_rate if commission_rate > 0 else change_pct

            elif factor == "退款率":
                # 退款率变化 -> 退款变化
                new_refund_rate = refund_rate + change_pct
                new_refund = total_revenue * new_refund_rate
                factor_change_rate = change_pct / refund_rate if refund_rate > 0 else change_pct

            elif factor == "汇率":
                # 汇率变化 -> 本币收入变化，各项费用同比例变化
                new_revenue = total_revenue * (1 + change_pct)
                new_commission = total_commission * (1 + change_pct)
                new_fee = total_fee * (1 + change_pct)
                new_refund = total_refund * (1 + change_pct)
                # 运费假设以本币计，不变

            elif factor == "运费":
                # 运费变化
                new_shipping = total_shipping * (1 + change_pct)

            elif factor == "销量":
                # 销量变化 -> 所有项目同比例变化
                new_revenue = total_revenue * (1 + change_pct)
                new_commission = total_commission * (1 + change_pct)
                new_fee = total_fee * (1 + change_pct)
                new_shipping = total_shipping * (1 + change_pct)
                new_refund = total_refund * (1 + change_pct)

            # 计算变动后利润
            new_profit = new_revenue - new_commission - new_fee - new_shipping - new_refund

            profit_impact = new_profit - base_profit
            profit_change_rate = profit_impact / base_profit if base_profit != 0 else 0

            # 弹性系数 = 利润变化率 / 因素变化率
            if factor_change_rate != 0:
                elasticity = profit_change_rate / factor_change_rate
            else:
                elasticity = 0.0

            return {
                "变动因素": factor,
                "变动幅度": round(change_pct, 4),
                "基准利润": round(base_profit, 2),
                "变动后利润": round(new_profit, 2),
                "利润影响": round(profit_impact, 2),
                "利润变化率": round(profit_change_rate, 4),
                "弹性系数": round(elasticity, 4),
                "场景描述": description,
            }

        except Exception as e:
            return {
                "变动因素": "",
                "变动幅度": 0.0,
                "基准利润": 0.0,
                "变动后利润": 0.0,
                "利润影响": 0.0,
                "利润变化率": 0.0,
                "弹性系数": 0.0,
                "场景描述": f"分析过程发生错误：{str(e)}",
            }


# ============================================================================
# 便捷函数
# ============================================================================

def create_forecast_engine(df: Optional[pd.DataFrame] = None) -> ForecastEngine:
    """
    便捷函数：创建预测引擎实例

    Args:
        df: 订单数据DataFrame

    Returns:
        ForecastEngine: 预测引擎实例
    """
    return ForecastEngine(df)


def quick_sales_forecast(
    df: pd.DataFrame,
    days: int = 30,
    method: str = "weighted",
) -> Dict[str, Any]:
    """
    便捷函数：快速进行销量预测

    Args:
        df: 订单数据DataFrame
        days: 预测天数
        method: 预测方法

    Returns:
        Dict: 预测结果
    """
    engine = ForecastEngine(df)
    return engine.sales_forecast(days=days, method=method)


def quick_profit_simulation(
    df: pd.DataFrame,
    params: Optional[Dict[str, float]] = None,
) -> Dict[str, Any]:
    """
    便捷函数：快速进行利润模拟

    Args:
        df: 订单数据DataFrame
        params: 模拟参数

    Returns:
        Dict: 模拟结果
    """
    engine = ForecastEngine(df)
    return engine.profit_simulation(params=params)


# ============================================================================
# 模块自测
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("跨境财务预测与模拟引擎 - 模块自测")
    print("=" * 60)

    # 生成测试数据
    np.random.seed(42)
    dates = pd.date_range(start="2026-01-01", end="2026-03-31", freq="D")
    test_data = []

    for i, date in enumerate(dates):
        # 模拟每日2-5个订单
        num_orders = np.random.randint(2, 6)
        for j in range(num_orders):
            base_qty = np.random.randint(1, 10)
            base_price = np.random.uniform(20, 100)
            amount = base_qty * base_price
            currency = np.random.choice(["USD", "EUR", "GBP"], p=[0.6, 0.25, 0.15])

            test_data.append({
                "订单号": f"ORD-{i:04d}-{j:02d}",
                "平台": np.random.choice(["Amazon", "eBay", "Shopee"]),
                "商品名称": f"商品-{np.random.randint(1, 20)}",
                "SKU": f"SKU-{np.random.randint(100, 999)}",
                "数量": base_qty,
                "订单金额": round(amount, 2),
                "佣金": round(amount * 0.15, 2),
                "手续费": round(amount * 0.02, 2),
                "运费": round(amount * 0.10, 2),
                "实际到账": round(amount * 0.73, 2),
                "退款金额": round(amount * 0.03 if np.random.random() < 0.1 else 0, 2),
                "交易状态": np.random.choice(["已完成", "已发货", "已退款"], p=[0.8, 0.15, 0.05]),
                "币种": currency,
                "订单时间": date.strftime("%Y-%m-%d"),
            })

    test_df = pd.DataFrame(test_data)
    print(f"\n测试数据量：{len(test_df)} 条订单")
    print(f"日期范围：{dates[0].strftime('%Y-%m-%d')} ~ {dates[-1].strftime('%Y-%m-%d')}")

    engine = ForecastEngine(test_df)

    # 测试1: 销量预测
    print("\n" + "-" * 60)
    print("【测试1】销量预测（加权移动平均）")
    print("-" * 60)
    forecast = engine.sales_forecast(days=15, method="weighted")
    print(f"方法说明：{forecast['方法说明']}")
    print(f"预测天数：{len(forecast['预测日期列表'])}")
    if forecast["预测日期列表"]:
        print(f"首日预测：{forecast['预测日期列表'][0]} - 销量: {forecast['预测销量列表'][0]}, 金额: {forecast['预测金额列表'][0]}")
        print(f"末日预测：{forecast['预测日期列表'][-1]} - 销量: {forecast['预测销量列表'][-1]}, 金额: {forecast['预测金额列表'][-1]}")
        print(f"置信区间：{forecast['置信区间下限'][0]:.2f} ~ {forecast['置信区间上限'][0]:.2f}")

    # 测试2: 利润模拟
    print("\n" + "-" * 60)
    print("【测试2】利润模拟")
    print("-" * 60)
    sim_params = {
        "佣金率变化": 0.05,
        "退款率变化": 0.10,
        "汇率波动": -0.02,
        "价格调整": 0.08,
    }
    sim_result = engine.profit_simulation(params=sim_params)
    print(f"基准利润：{sim_result['基准利润']:.2f}")
    print(f"模拟利润：{sim_result['模拟利润']:.2f}")
    print(f"利润变化：{sim_result['利润变化']:.2f} ({sim_result['利润变化率']*100:.2f}%)")
    print(f"各参数影响权重：")
    for k, v in sim_result["各参数影响权重"].items():
        print(f"  - {k}: {v*100:.2f}%")

    # 测试3: 汇率对冲分析
    print("\n" + "-" * 60)
    print("【测试3】汇率对冲分析")
    print("-" * 60)
    hedge_result = engine.exchange_rate_hedging()
    print(f"总风险敞口：{hedge_result['总风险敞口']:.2f} CNY")
    print(f"建议对冲比例：{hedge_result['建议对冲比例']*100:.1f}%")
    print(f"对冲成本估算：{hedge_result['对冲成本估算']:.2f} CNY/月")
    print(f"各币种敞口：")
    for curr, info in hedge_result["风险敞口"].items():
        print(f"  - {curr}: {info['外币金额']:.2f} ({info['折合人民币']:.2f} CNY, 占比{info['占比']*100:.1f}%)")
    print(f"情景分析：")
    for name, data in hedge_result["情景分析"].items():
        print(f"  - {name} ({data['汇率变动']}): 利润影响 {data['利润影响']:.2f} CNY")

    # 测试4: What-If 分析
    print("\n" + "-" * 60)
    print("【测试4】单因素敏感性分析")
    print("-" * 60)
    for scenario in ["price_up", "fx_down", "volume_up", "commission_up"]:
        result = engine.what_if_analysis(scenario)
        print(f"\n场景: {scenario} - {result['场景描述']}")
        print(f"  基准利润：{result['基准利润']:.2f}")
        print(f"  变动后利润：{result['变动后利润']:.2f}")
        print(f"  利润影响：{result['利润影响']:.2f} ({result['利润变化率']*100:.2f}%)")
        print(f"  弹性系数：{result['弹性系数']:.4f}")

    # 测试5: 空数据容错
    print("\n" + "-" * 60)
    print("【测试5】空数据容错测试")
    print("-" * 60)
    empty_engine = ForecastEngine(None)
    empty_forecast = empty_engine.sales_forecast()
    print(f"空DataFrame预测结果不为None: {empty_forecast is not None}")
    print(f"空DataFrame预测日期列表为空: {len(empty_forecast['预测日期列表']) == 0}")

    empty_sim = empty_engine.profit_simulation()
    print(f"空DataFrame利润模拟基准利润为0: {empty_sim['基准利润'] == 0}")

    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
=======
预测与模拟引擎 - 销量预测、利润模拟、汇率对冲建议
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import PolynomialFeatures
import warnings
warnings.filterwarnings('ignore')


class ForecastEngine:
    """预测与模拟引擎"""

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._preprocess()

    def _preprocess(self):
        """数据预处理"""
        numeric_cols = ['订单金额', '佣金', '手续费', '运费', '实际到账', '数量']
        for col in numeric_cols:
            if col in self.df.columns:
                self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)

        if '日期' in self.df.columns:
            self.df['日期'] = pd.to_datetime(self.df['日期'], errors='coerce')

    def sales_forecast(self, days: int = 30) -> Dict:
        """销量预测"""
        if '日期' not in self.df.columns or '订单金额' not in self.df.columns:
            return {"错误": "缺少日期或订单金额数据"}

        # 按日期聚合
        daily_sales = self.df.groupby(self.df['日期'].dt.date).agg({
            '订单金额': 'sum',
            '数量': 'sum'
        }).reset_index()
        daily_sales['日期'] = pd.to_datetime(daily_sales['日期'])
        daily_sales = daily_sales.sort_values('日期')

        if len(daily_sales) < 7:
            return {"错误": "数据不足，至少需要7天数据"}

        # 创建特征
        daily_sales['天数'] = range(len(daily_sales))
        daily_sales['星期'] = daily_sales['日期'].dt.dayofweek
        daily_sales['月份'] = daily_sales['日期'].dt.month
        daily_sales['是否周末'] = (daily_sales['星期'] >= 5).astype(int)

        # 使用最近30天数据训练
        train_data = daily_sales.tail(min(30, len(daily_sales)))

        # 简单线性回归预测
        X = train_data[['天数', '是否周末']].values
        y_revenue = train_data['订单金额'].values
        y_quantity = train_data['数量'].values

        model_revenue = LinearRegression()
        model_quantity = LinearRegression()

        model_revenue.fit(X, y_revenue)
        model_quantity.fit(X, y_quantity)

        # 预测未来days天
        last_day = daily_sales['天数'].max()
        future_dates = []
        future_revenue = []
        future_quantity = []

        for i in range(1, days + 1):
            future_day = last_day + i
            future_date = daily_sales['日期'].max() + timedelta(days=i)
            is_weekend = 1 if future_date.weekday() >= 5 else 0

            X_future = np.array([[future_day, is_weekend]])
            pred_revenue = max(0, model_revenue.predict(X_future)[0])
            pred_quantity = max(0, model_quantity.predict(X_future)[0])

            future_dates.append(future_date.strftime("%m-%d"))
            future_revenue.append(pred_revenue)
            future_quantity.append(pred_quantity)

        # 计算趋势
        recent_avg = np.mean(daily_sales['订单金额'].tail(7))
        forecast_avg = np.mean(future_revenue[:7])
        trend = (forecast_avg - recent_avg) / recent_avg * 100 if recent_avg > 0 else 0

        return {
            "预测天数": days,
            "预测日期": future_dates,
            "预测销售额": [f"{r:.2f}" for r in future_revenue],
            "预测销量": [int(q) for q in future_quantity],
            "总预测销售额": f"{sum(future_revenue):.2f}",
            "总预测销量": int(sum(future_quantity)),
            "日均预测": f"{np.mean(future_revenue):.2f}",
            "趋势": "上升" if trend > 5 else "下降" if trend < -5 else "平稳",
            "趋势幅度": f"{trend:.1f}%",
            "置信度": "中" if len(train_data) > 14 else "低"
        }

    def profit_simulation(self, scenarios: List[Dict] = None) -> Dict:
        """利润模拟"""
        if scenarios is None:
            scenarios = [
                {"name": "当前情况", "price_change": 0, "cost_change": 0, "volume_change": 0},
                {"name": "提价10%", "price_change": 10, "cost_change": 0, "volume_change": -5},
                {"name": "降价10%", "price_change": -10, "cost_change": 0, "volume_change": 15},
                {"name": "优化成本", "price_change": 0, "cost_change": -10, "volume_change": 0},
            ]

        current_revenue = self.df['订单金额'].sum()
        current_profit = self.df['实际到账'].sum()
        current_orders = len(self.df)

        results = []
        for scenario in scenarios:
            price_mult = 1 + scenario["price_change"] / 100
            cost_mult = 1 + scenario["cost_change"] / 100
            volume_mult = 1 + scenario["volume_change"] / 100

            new_revenue = current_revenue * price_mult * volume_mult
            new_cost = (current_revenue - current_profit) * cost_mult * volume_mult
            new_profit = new_revenue - new_cost
            new_orders = int(current_orders * volume_mult)

            results.append({
                "场景": scenario["name"],
                "订单量": new_orders,
                "收入": f"{new_revenue:.2f}",
                "利润": f"{new_profit:.2f}",
                "利润率": f"{(new_profit/new_revenue*100):.1f}%" if new_revenue > 0 else "0%",
                "利润变化": f"{(new_profit - current_profit)/current_profit*100:+.1f}%" if current_profit > 0 else "0%",
                "vs当前": "🔥 最优" if new_profit == max([r["利润"] for r in results + [{"利润": new_profit}]]) else ""
            })

        # 找出最优方案
        best = max(results, key=lambda x: float(x["利润"]))

        return {
            "当前状态": {
                "订单量": current_orders,
                "收入": f"{current_revenue:.2f}",
                "利润": f"{current_profit:.2f}"
            },
            "模拟结果": results,
            "最优方案": best["场景"],
            "建议": f"建议采用'{best['场景']}'方案，预计利润提升{best['利润变化']}"
        }

    def exchange_rate_hedging(self, currency: str = "USD", amount: float = 10000) -> Dict:
        """汇率对冲建议"""
        # 模拟当前汇率和近期波动
        current_rates = {
            "USD": 7.25,
            "EUR": 7.85,
            "GBP": 9.15,
            "JPY": 0.049
        }

        if currency not in current_rates:
            return {"错误": f"不支持的货币: {currency}"}

        current_rate = current_rates[currency]

        # 模拟近期波动数据
        np.random.seed(42)
        recent_rates = current_rate + np.random.normal(0, current_rate * 0.01, 30)
        volatility = np.std(recent_rates) / np.mean(recent_rates) * 100

        # 计算不同对冲比例的效果
        hedging_scenarios = []
        for hedge_ratio in [0, 25, 50, 75, 100]:
            hedged_amount = amount * hedge_ratio / 100
            unhedged_amount = amount - hedged_amount

            # 假设汇率波动±2%
            best_case = unhedged_amount * (1 + 0.02) + hedged_amount
            worst_case = unhedged_amount * (1 - 0.02) + hedged_amount
            expected = (best_case + worst_case) / 2

            hedging_scenarios.append({
                "对冲比例": f"{hedge_ratio}%",
                "对冲金额": f"{hedged_amount:.2f}",
                "未对冲金额": f"{unhedged_amount:.2f}",
                "最佳情况": f"{best_case:.2f}",
                "最差情况": f"{worst_case:.2f}",
                "预期收益": f"{expected:.2f}",
                "风险等级": "高" if hedge_ratio < 25 else "中" if hedge_ratio < 75 else "低"
            })

        # 推荐对冲比例
        recommended = 50 if volatility > 3 else 25 if volatility > 1.5 else 0

        return {
            "货币": currency,
            "当前汇率": f"{current_rate:.4f}",
            "波动率": f"{volatility:.2f}%",
            "待对冲金额": amount,
            "对冲方案": hedging_scenarios,
            "推荐对冲比例": f"{recommended}%",
            "推荐理由": f"当前{currency}波动率{volatility:.1f}%，建议对冲{recommended}%降低风险" if recommended > 0 else "当前汇率稳定，暂不需要对冲",
            "操作建议": [
                "使用远期外汇合约锁定汇率" if recommended > 0 else "继续观察汇率走势",
                "分批结汇降低时点风险" if volatility > 2 else "按需结汇",
                "关注央行政策变化对汇率的影响"
            ]
        }

    def inventory_optimization(self) -> Dict:
        """库存优化建议"""
        if 'SKU' not in self.df.columns or '数量' not in self.df.columns:
            return {"错误": "缺少SKU或数量数据"}

        # 计算每个SKU的销售速度和库存周转
        sku_stats = self.df.groupby('SKU').agg({
            '数量': 'sum',
            '订单金额': 'sum'
        }).reset_index()

        sku_stats['日均销量'] = sku_stats['数量'] / 30  # 假设30天数据
        sku_stats['周转天数'] = 30  # 假设当前库存为30天销量

        # 分类
        fast_moving = sku_stats[sku_stats['日均销量'] > sku_stats['日均销量'].quantile(0.75)]
        slow_moving = sku_stats[sku_stats['日均销量'] < sku_stats['日均销量'].quantile(0.25)]

        recommendations = []

        # 畅销品建议
        for _, sku in fast_moving.head(5).iterrows():
            recommendations.append({
                "SKU": sku['SKU'],
                "类型": "畅销品",
                "日均销量": f"{sku['日均销量']:.1f}",
                "建议": "增加安全库存至45天",
                "补货量": f"{int(sku['日均销量'] * 45)}"
            })

        # 滞销品建议
        for _, sku in slow_moving.head(5).iterrows():
            recommendations.append({
                "SKU": sku['SKU'],
                "类型": "滞销品",
                "日均销量": f"{sku['日均销量']:.1f}",
                "建议": "减少库存至15天或促销清仓",
                "建议库存": f"{int(sku['日均销量'] * 15)}"
            })

        return {
            "SKU总数": len(sku_stats),
            "畅销品数": len(fast_moving),
            "滞销品数": len(slow_moving),
            "库存建议": recommendations,
            "总体建议": [
                f"畅销品({len(fast_moving)}个)增加安全库存，避免断货",
                f"滞销品({len(slow_moving)}个)考虑促销或下架",
                "定期review库存周转率，优化资金占用"
            ]
        }

    def seasonality_analysis(self) -> Dict:
        """季节性分析"""
        if '日期' not in self.df.columns or '订单金额' not in self.df.columns:
            return {"错误": "缺少日期或订单金额数据"}

        self.df['月份'] = self.df['日期'].dt.month
        self.df['星期'] = self.df['日期'].dt.dayofweek

        # 月度分析
        monthly = self.df.groupby('月份')['订单金额'].sum()
        peak_month = monthly.idxmax()
        low_month = monthly.idxmin()

        # 周内分析
        weekly = self.df.groupby('星期')['订单金额'].sum()
        peak_day = weekly.idxmax()
        low_day = weekly.idxmin()

        day_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']

        return {
            "销售旺季": f"{peak_month}月",
            "销售淡季": f"{low_month}月",
            "周内高峰": day_names[peak_day],
            "周内低谷": day_names[low_day],
            "月度分布": {f"{m}月": f"{v:.2f}" for m, v in monthly.items()},
            "建议": [
                f"在{peak_month}月前提前备货，加大营销投入",
                f"{low_month}月可考虑清仓促销或开发新品",
                f"{day_names[peak_day]}是销售高峰，适合上新和促销",
                f"{day_names[low_day]}销售较低，可安排运营复盘"
            ]
        }
>>>>>>> 2cfa2d366e0b90b52fcc7aca9cd5cabe6420670e
