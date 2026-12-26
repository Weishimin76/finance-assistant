# -*- coding: utf-8 -*-
"""
跨境财务智能诊断模块
纯 Python/pandas 实现，不依赖外部 API
所有方法均有异常处理，优雅降级返回默认值
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings

warnings.filterwarnings('ignore')


class SmartDiagnosis:
    """跨境财务智能诊断核心类"""

    # 必需的中文列名
    REQUIRED_COLUMNS = [
        '订单号', '平台', '商品名称', 'SKU', '数量',
        '订单金额', '佣金', '手续费', '运费', '实际到账',
        '退款金额', '交易状态', '币种', '订单时间'
    ]

    # 数值型列
    NUMERIC_COLUMNS = [
        '数量', '订单金额', '佣金', '手续费', '运费',
        '实际到账', '退款金额'
    ]

    def __init__(self, df=None):
        """
        初始化智能诊断器

        参数:
            df: pandas DataFrame，跨境订单数据
                数据列为中文：订单号、平台、商品名称、SKU、数量、订单金额、
                佣金、手续费、运费、实际到账、退款金额、交易状态、币种、订单时间等
        """
        try:
            if df is None or df.empty:
                self.df = pd.DataFrame()
                self.is_valid = False
                return

            # 确保是 DataFrame
            if not isinstance(df, pd.DataFrame):
                self.df = pd.DataFrame()
                self.is_valid = False
                return

            self.df = df.copy()
            self.is_valid = True

            # 预处理数值列
            self._preprocess_numeric()

            # 预处理时间列
            self._preprocess_datetime()

            # 计算利润列
            self._calculate_profit()

        except Exception as e:
            print(f"[SmartDiagnosis] 初始化异常: {str(e)}")
            self.df = pd.DataFrame()
            self.is_valid = False

    def _preprocess_numeric(self):
        """预处理数值型列，转换为数值类型，失败则填充0"""
        try:
            for col in self.NUMERIC_COLUMNS:
                if col in self.df.columns:
                    self.df[col] = pd.to_numeric(self.df[col], errors='coerce').fillna(0)
                else:
                    self.df[col] = 0
        except Exception as e:
            print(f"[SmartDiagnosis] 数值预处理异常: {str(e)}")

    def _preprocess_datetime(self):
        """预处理时间列"""
        try:
            if '订单时间' in self.df.columns:
                self.df['订单时间'] = pd.to_datetime(self.df['订单时间'], errors='coerce')
            else:
                self.df['订单时间'] = pd.NaT
        except Exception as e:
            print(f"[SmartDiagnosis] 时间预处理异常: {str(e)}")

    def _calculate_profit(self):
        """
        计算每笔订单的利润
        利润 = 实际到账 - 退款金额 - 成本（如有成本列则使用，否则按订单金额的60%估算）
        """
        try:
            actual_received = self.df.get('实际到账', pd.Series([0] * len(self.df))).fillna(0)
            refund = self.df.get('退款金额', pd.Series([0] * len(self.df))).fillna(0)

            # 检查是否有成本列
            cost_col = None
            for col_name in ['成本', '商品成本', '采购成本', '成本金额']:
                if col_name in self.df.columns:
                    cost_col = col_name
                    break

            if cost_col:
                cost = pd.to_numeric(self.df[cost_col], errors='coerce').fillna(0)
            else:
                # 估算成本：按订单金额的60%估算
                order_amount = self.df.get('订单金额', pd.Series([0] * len(self.df))).fillna(0)
                cost = order_amount * 0.6

            # 利润 = 实际到账 - 退款金额 - 成本
            self.df['利润'] = actual_received - refund - cost

            # 利润率
            order_amount = self.df.get('订单金额', pd.Series([0] * len(self.df))).fillna(0)
            self.df['利润率'] = np.where(
                order_amount != 0,
                self.df['利润'] / order_amount,
                0
            )

        except Exception as e:
            print(f"[SmartDiagnosis] 利润计算异常: {str(e)}")
            self.df['利润'] = 0
            self.df['利润率'] = 0

    def _safe_get(self, col_name, default=0):
        """安全获取列，不存在则返回默认值序列"""
        try:
            if col_name in self.df.columns:
                return self.df[col_name]
            return pd.Series([default] * len(self.df))
        except Exception:
            return pd.Series([default] * len(self.df))

    def run_full_diagnosis(self):
        """
        运行完整诊断，返回完整诊断报告字典

        返回:
            dict: 包含异常订单、利润黑洞、现金流风险三大部分的诊断报告
        """
        try:
            if not self.is_valid or self.df.empty:
                return {
                    '诊断时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    '数据状态': '无效或空数据',
                    '订单总数': 0,
                    '异常订单': self._empty_anomaly_result(),
                    '利润黑洞': self._empty_blackhole_result(),
                    '现金流风险': self._empty_cashflow_result()
                }

            # 并行执行三个诊断模块
            anomaly_result = self.detect_anomaly_orders()
            blackhole_result = self.analyze_profit_blackholes()
            cashflow_result = self.analyze_cashflow_risk()

            report = {
                '诊断时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '数据状态': '正常',
                '订单总数': len(self.df),
                '总订单金额': round(float(self.df['订单金额'].sum()), 2),
                '总实际到账': round(float(self.df['实际到账'].sum()), 2),
                '总利润': round(float(self.df['利润'].sum()), 2),
                '平均利润率': round(float(self.df['利润率'].mean() * 100), 2),
                '异常订单': anomaly_result,
                '利润黑洞': blackhole_result,
                '现金流风险': cashflow_result
            }

            return report

        except Exception as e:
            print(f"[SmartDiagnosis] 完整诊断异常: {str(e)}")
            return {
                '诊断时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                '数据状态': f'诊断异常: {str(e)}',
                '订单总数': 0,
                '异常订单': self._empty_anomaly_result(),
                '利润黑洞': self._empty_blackhole_result(),
                '现金流风险': self._empty_cashflow_result()
            }

    def _empty_anomaly_result(self):
        """空的异常订单结果"""
        return {
            '异常订单数': 0,
            '异常订单列表': [],
            '异常类型统计': {}
        }

    def _empty_blackhole_result(self):
        """空的利润黑洞结果"""
        return {
            '黑洞列表': [],
            '影响金额': 0,
            '建议': []
        }

    def _empty_cashflow_result(self):
        """空的现金流风险结果"""
        return {
            '风险等级': '无数据',
            '风险项列表': [],
            '建议': []
        }

    def detect_anomaly_orders(self):
        """
        检测异常订单（金额异常大/小、退款率过高、负利润订单等）

        返回:
            dict: {异常订单数, 异常订单列表, 异常类型统计}
        """
        try:
            if not self.is_valid or self.df.empty:
                return self._empty_anomaly_result()

            df = self.df.copy()
            anomalies = []
            anomaly_types = {}

            # ---- 1. 负利润订单 ----
            try:
                negative_profit = df[df['利润'] < 0].copy()
                if not negative_profit.empty:
                    for _, row in negative_profit.iterrows():
                        anomaly = {
                            '订单号': str(row.get('订单号', '')),
                            '平台': str(row.get('平台', '')),
                            '商品名称': str(row.get('商品名称', '')),
                            'SKU': str(row.get('SKU', '')),
                            '异常类型': '负利润订单',
                            '异常描述': f"利润为 {round(float(row['利润']), 2)}，利润率 {round(float(row['利润率'] * 100), 2)}%",
                            '订单金额': round(float(row.get('订单金额', 0)), 2),
                            '实际到账': round(float(row.get('实际到账', 0)), 2),
                            '利润': round(float(row['利润']), 2),
                            '严重程度': '高' if float(row['利润']) < -100 else '中'
                        }
                        anomalies.append(anomaly)
                    anomaly_types['负利润订单'] = len(negative_profit)
            except Exception as e:
                print(f"[SmartDiagnosis] 负利润检测异常: {str(e)}")

            # ---- 2. 金额异常大的订单（超过均值3倍标准差） ----
            try:
                order_amount = df['订单金额']
                if len(order_amount) > 10 and order_amount.std() > 0:
                    mean_val = order_amount.mean()
                    std_val = order_amount.std()
                    threshold_high = mean_val + 3 * std_val
                    high_amount = df[df['订单金额'] > threshold_high].copy()
                    if not high_amount.empty:
                        for _, row in high_amount.iterrows():
                            # 避免重复添加同一订单
                            order_id = str(row.get('订单号', ''))
                            existing = [a for a in anomalies if a['订单号'] == order_id and a['异常类型'] == '金额异常大']
                            if not existing:
                                anomaly = {
                                    '订单号': order_id,
                                    '平台': str(row.get('平台', '')),
                                    '商品名称': str(row.get('商品名称', '')),
                                    'SKU': str(row.get('SKU', '')),
                                    '异常类型': '金额异常大',
                                    '异常描述': f"订单金额 {round(float(row['订单金额']), 2)}，超过均值 {round(mean_val, 2)} + 3倍标准差",
                                    '订单金额': round(float(row.get('订单金额', 0)), 2),
                                    '实际到账': round(float(row.get('实际到账', 0)), 2),
                                    '利润': round(float(row['利润']), 2),
                                    '严重程度': '中'
                                }
                                anomalies.append(anomaly)
                        anomaly_types['金额异常大'] = len(high_amount)
            except Exception as e:
                print(f"[SmartDiagnosis] 金额异常检测异常: {str(e)}")

            # ---- 3. 金额异常小的订单（低于均值的10%且大于0） ----
            try:
                order_amount = df['订单金额']
                positive_orders = order_amount[order_amount > 0]
                if len(positive_orders) > 10:
                    mean_val = positive_orders.mean()
                    threshold_low = mean_val * 0.1
                    low_amount = df[(df['订单金额'] > 0) & (df['订单金额'] < threshold_low)].copy()
                    if not low_amount.empty:
                        for _, row in low_amount.iterrows():
                            order_id = str(row.get('订单号', ''))
                            existing = [a for a in anomalies if a['订单号'] == order_id and a['异常类型'] == '金额异常小']
                            if not existing:
                                anomaly = {
                                    '订单号': order_id,
                                    '平台': str(row.get('平台', '')),
                                    '商品名称': str(row.get('商品名称', '')),
                                    'SKU': str(row.get('SKU', '')),
                                    '异常类型': '金额异常小',
                                    '异常描述': f"订单金额 {round(float(row['订单金额']), 2)}，低于均值 {round(mean_val, 2)} 的10%",
                                    '订单金额': round(float(row.get('订单金额', 0)), 2),
                                    '实际到账': round(float(row.get('实际到账', 0)), 2),
                                    '利润': round(float(row['利润']), 2),
                                    '严重程度': '低'
                                }
                                anomalies.append(anomaly)
                        anomaly_types['金额异常小'] = len(low_amount)
            except Exception as e:
                print(f"[SmartDiagnosis] 低金额异常检测异常: {str(e)}")

            # ---- 4. 全额退款订单 ----
            try:
                full_refund = df[
                    (df['退款金额'] > 0) &
                    (df['订单金额'] > 0) &
                    (df['退款金额'] >= df['订单金额'] * 0.95)
                ].copy()
                if not full_refund.empty:
                    for _, row in full_refund.iterrows():
                        order_id = str(row.get('订单号', ''))
                        existing = [a for a in anomalies if a['订单号'] == order_id and a['异常类型'] == '全额退款']
                        if not existing:
                            anomaly = {
                                '订单号': order_id,
                                '平台': str(row.get('平台', '')),
                                '商品名称': str(row.get('商品名称', '')),
                                'SKU': str(row.get('SKU', '')),
                                '异常类型': '全额退款',
                                '异常描述': f"退款金额 {round(float(row['退款金额']), 2)}，订单金额 {round(float(row['订单金额']), 2)}",
                                '订单金额': round(float(row.get('订单金额', 0)), 2),
                                '实际到账': round(float(row.get('实际到账', 0)), 2),
                                '利润': round(float(row['利润']), 2),
                                '严重程度': '高'
                            }
                            anomalies.append(anomaly)
                    anomaly_types['全额退款'] = len(full_refund)
            except Exception as e:
                print(f"[SmartDiagnosis] 全额退款检测异常: {str(e)}")

            # ---- 5. 佣金比例异常高（超过订单金额50%） ----
            try:
                high_commission = df[
                    (df['订单金额'] > 0) &
                    (df['佣金'] > df['订单金额'] * 0.5)
                ].copy()
                if not high_commission.empty:
                    for _, row in high_commission.iterrows():
                        order_id = str(row.get('订单号', ''))
                        commission_rate = round(float(row['佣金'] / row['订单金额'] * 100), 2) if row['订单金额'] > 0 else 0
                        existing = [a for a in anomalies if a['订单号'] == order_id and a['异常类型'] == '佣金异常高']
                        if not existing:
                            anomaly = {
                                '订单号': order_id,
                                '平台': str(row.get('平台', '')),
                                '商品名称': str(row.get('商品名称', '')),
                                'SKU': str(row.get('SKU', '')),
                                '异常类型': '佣金异常高',
                                '异常描述': f"佣金比例 {commission_rate}%，佣金 {round(float(row['佣金']), 2)}",
                                '订单金额': round(float(row.get('订单金额', 0)), 2),
                                '实际到账': round(float(row.get('实际到账', 0)), 2),
                                '利润': round(float(row['利润']), 2),
                                '严重程度': '中'
                            }
                            anomalies.append(anomaly)
                    anomaly_types['佣金异常高'] = len(high_commission)
            except Exception as e:
                print(f"[SmartDiagnosis] 佣金异常检测异常: {str(e)}")

            # ---- 6. 实际到账为0但订单金额大于0 ----
            try:
                zero_received = df[
                    (df['订单金额'] > 0) &
                    (df['实际到账'] <= 0) &
                    (df['退款金额'] < df['订单金额'] * 0.9)
                ].copy()
                if not zero_received.empty:
                    for _, row in zero_received.iterrows():
                        order_id = str(row.get('订单号', ''))
                        existing = [a for a in anomalies if a['订单号'] == order_id and a['异常类型'] == '到账异常']
                        if not existing:
                            anomaly = {
                                '订单号': order_id,
                                '平台': str(row.get('平台', '')),
                                '商品名称': str(row.get('商品名称', '')),
                                'SKU': str(row.get('SKU', '')),
                                '异常类型': '到账异常',
                                '异常描述': f"订单金额 {round(float(row['订单金额']), 2)}，但实际到账为 {round(float(row['实际到账']), 2)}",
                                '订单金额': round(float(row.get('订单金额', 0)), 2),
                                '实际到账': round(float(row.get('实际到账', 0)), 2),
                                '利润': round(float(row['利润']), 2),
                                '严重程度': '高'
                            }
                            anomalies.append(anomaly)
                    anomaly_types['到账异常'] = len(zero_received)
            except Exception as e:
                print(f"[SmartDiagnosis] 到账异常检测异常: {str(e)}")

            # 按严重程度排序
            severity_order = {'高': 0, '中': 1, '低': 2}
            anomalies.sort(key=lambda x: severity_order.get(x['严重程度'], 3))

            return {
                '异常订单数': len(anomalies),
                '异常订单列表': anomalies,
                '异常类型统计': anomaly_types
            }

        except Exception as e:
            print(f"[SmartDiagnosis] 异常订单检测异常: {str(e)}")
            return self._empty_anomaly_result()

    def analyze_profit_blackholes(self):
        """
        分析利润黑洞（高佣金低利润SKU、高退款率商品、低转化平台）

        返回:
            dict: {黑洞列表, 影响金额, 建议}
        """
        try:
            if not self.is_valid or self.df.empty:
                return self._empty_blackhole_result()

            df = self.df.copy()
            blackholes = []
            total_impact = 0
            suggestions = []

            # ---- 1. 高佣金低利润SKU ----
            try:
                if 'SKU' in df.columns and df['SKU'].notna().any():
                    sku_stats = df.groupby('SKU').agg({
                        '订单金额': 'sum',
                        '佣金': 'sum',
                        '利润': 'sum',
                        '订单号': 'count'
                    }).rename(columns={'订单号': '订单数'})

                    sku_stats = sku_stats[sku_stats['订单金额'] > 0].copy()
                    sku_stats['佣金率'] = sku_stats['佣金'] / sku_stats['订单金额']
                    sku_stats['利润率'] = np.where(
                        sku_stats['订单金额'] != 0,
                        sku_stats['利润'] / sku_stats['订单金额'],
                        0
                    )

                    # 筛选佣金率>30% 且 利润率<10% 的SKU
                    bad_skus = sku_stats[
                        (sku_stats['佣金率'] > 0.3) &
                        (sku_stats['利润率'] < 0.1) &
                        (sku_stats['订单数'] >= 3)
                    ].sort_values('利润', ascending=True).head(10)

                    for sku, row in bad_skus.iterrows():
                        impact = abs(float(row['利润'])) if row['利润'] < 0 else float(row['订单金额'] * 0.1 - row['利润'])
                        total_impact += impact
                        blackholes.append({
                            '黑洞类型': '高佣金低利润SKU',
                            '对象': str(sku),
                            '订单数': int(row['订单数']),
                            '订单金额': round(float(row['订单金额']), 2),
                            '佣金': round(float(row['佣金']), 2),
                            '佣金率': round(float(row['佣金率'] * 100), 2),
                            '利润': round(float(row['利润']), 2),
                            '利润率': round(float(row['利润率'] * 100), 2),
                            '影响金额': round(impact, 2),
                            '严重程度': '高' if row['利润率'] < 0 else '中'
                        })

                    if len(bad_skus) > 0:
                        suggestions.append(
                            f"发现 {len(bad_skus)} 个高佣金低利润SKU，建议优化定价或与平台协商佣金费率"
                        )
            except Exception as e:
                print(f"[SmartDiagnosis] SKU利润黑洞分析异常: {str(e)}")

            # ---- 2. 高退款率商品 ----
            try:
                if '商品名称' in df.columns and df['商品名称'].notna().any():
                    product_stats = df.groupby('商品名称').agg({
                        '订单金额': 'sum',
                        '退款金额': 'sum',
                        '利润': 'sum',
                        '订单号': 'count'
                    }).rename(columns={'订单号': '订单数'})

                    product_stats = product_stats[product_stats['订单金额'] > 0].copy()
                    product_stats['退款率'] = product_stats['退款金额'] / product_stats['订单金额']
                    product_stats['利润率'] = np.where(
                        product_stats['订单金额'] != 0,
                        product_stats['利润'] / product_stats['订单金额'],
                        0
                    )

                    # 筛选退款率>20% 的商品
                    refund_products = product_stats[
                        (product_stats['退款率'] > 0.2) &
                        (product_stats['订单数'] >= 5)
                    ].sort_values('退款率', ascending=False).head(10)

                    for product, row in refund_products.iterrows():
                        impact = float(row['退款金额'])
                        total_impact += impact
                        blackholes.append({
                            '黑洞类型': '高退款率商品',
                            '对象': str(product),
                            '订单数': int(row['订单数']),
                            '订单金额': round(float(row['订单金额']), 2),
                            '退款金额': round(float(row['退款金额']), 2),
                            '退款率': round(float(row['退款率'] * 100), 2),
                            '利润': round(float(row['利润']), 2),
                            '利润率': round(float(row['利润率'] * 100), 2),
                            '影响金额': round(impact, 2),
                            '严重程度': '高' if row['退款率'] > 0.5 else '中'
                        })

                    if len(refund_products) > 0:
                        suggestions.append(
                            f"发现 {len(refund_products)} 个高退款率商品，建议检查商品质量、描述准确性和物流时效"
                        )
            except Exception as e:
                print(f"[SmartDiagnosis] 高退款率商品分析异常: {str(e)}")

            # ---- 3. 低利润平台 ----
            try:
                if '平台' in df.columns and df['平台'].notna().any():
                    platform_stats = df.groupby('平台').agg({
                        '订单金额': 'sum',
                        '实际到账': 'sum',
                        '利润': 'sum',
                        '订单号': 'count',
                        '佣金': 'sum',
                        '手续费': 'sum'
                    }).rename(columns={'订单号': '订单数'})

                    platform_stats = platform_stats[platform_stats['订单金额'] > 0].copy()
                    platform_stats['利润率'] = np.where(
                        platform_stats['订单金额'] != 0,
                        platform_stats['利润'] / platform_stats['订单金额'],
                        0
                    )
                    platform_stats['综合费率'] = np.where(
                        platform_stats['订单金额'] != 0,
                        (platform_stats['佣金'] + platform_stats['手续费']) / platform_stats['订单金额'],
                        0
                    )

                    # 筛选利润率低于整体平均水平50%的平台
                    overall_profit_rate = df['利润'].sum() / df['订单金额'].sum() if df['订单金额'].sum() > 0 else 0
                    low_profit_platforms = platform_stats[
                        platform_stats['利润率'] < overall_profit_rate * 0.5
                    ].sort_values('利润率', ascending=True).head(5)

                    for platform, row in low_profit_platforms.iterrows():
                        impact = float(row['订单金额'] * overall_profit_rate - row['利润'])
                        if impact > 0:
                            total_impact += impact
                        blackholes.append({
                            '黑洞类型': '低利润平台',
                            '对象': str(platform),
                            '订单数': int(row['订单数']),
                            '订单金额': round(float(row['订单金额']), 2),
                            '实际到账': round(float(row['实际到账']), 2),
                            '综合费率': round(float(row['综合费率'] * 100), 2),
                            '利润': round(float(row['利润']), 2),
                            '利润率': round(float(row['利润率'] * 100), 2),
                            '影响金额': round(max(impact, 0), 2),
                            '严重程度': '中' if row['利润率'] > 0 else '高'
                        })

                    if len(low_profit_platforms) > 0:
                        suggestions.append(
                            f"发现 {len(low_profit_platforms)} 个低利润平台，建议评估是否调整运营策略或减少投入"
                        )
            except Exception as e:
                print(f"[SmartDiagnosis] 低利润平台分析异常: {str(e)}")

            # ---- 4. 高运费低利润订单 ----
            try:
                if '运费' in df.columns:
                    shipping_stats = df.copy()
                    shipping_stats['运费占比'] = np.where(
                        shipping_stats['订单金额'] > 0,
                        shipping_stats['运费'] / shipping_stats['订单金额'],
                        0
                    )

                    high_shipping = shipping_stats[
                        (shipping_stats['运费占比'] > 0.4) &
                        (shipping_stats['利润'] < shipping_stats['订单金额'] * 0.1)
                    ]

                    if len(high_shipping) > 0:
                        shipping_impact = float(high_shipping['运费'].sum() * 0.3)
                        total_impact += shipping_impact
                        blackholes.append({
                            '黑洞类型': '高运费侵蚀利润',
                            '对象': '运费整体',
                            '订单数': int(len(high_shipping)),
                            '订单金额': round(float(high_shipping['订单金额'].sum()), 2),
                            '运费总额': round(float(high_shipping['运费'].sum()), 2),
                            '平均运费占比': round(float(high_shipping['运费占比'].mean() * 100), 2),
                            '利润': round(float(high_shipping['利润'].sum()), 2),
                            '影响金额': round(shipping_impact, 2),
                            '严重程度': '中'
                        })
                        suggestions.append(
                            f"发现 {len(high_shipping)} 笔订单运费占比过高，建议优化物流渠道或调整运费策略"
                        )
            except Exception as e:
                print(f"[SmartDiagnosis] 高运费分析异常: {str(e)}")

            # 按影响金额排序
            blackholes.sort(key=lambda x: x.get('影响金额', 0), reverse=True)

            # 添加通用建议
            if blackholes:
                suggestions.append("建议定期复盘利润黑洞，制定优化计划并跟踪执行效果")

            return {
                '黑洞列表': blackholes,
                '影响金额': round(total_impact, 2),
                '建议': suggestions
            }

        except Exception as e:
            print(f"[SmartDiagnosis] 利润黑洞分析异常: {str(e)}")
            return self._empty_blackhole_result()

    def analyze_cashflow_risk(self):
        """
        现金流风险评估（账期分析、退款波动、平台集中度风险）

        返回:
            dict: {风险等级, 风险项列表, 建议}
        """
        try:
            if not self.is_valid or self.df.empty:
                return self._empty_cashflow_result()

            df = self.df.copy()
            risks = []
            risk_score = 0  # 风险评分，越高越危险
            suggestions = []

            # ---- 1. 平台集中度风险 ----
            try:
                if '平台' in df.columns and df['平台'].notna().any():
                    platform_amount = df.groupby('平台')['订单金额'].sum()
                    total_amount = platform_amount.sum()

                    if total_amount > 0:
                        platform_share = platform_amount / total_amount
                        max_share = platform_share.max()
                        top_platform = platform_share.idxmax()

                        concentration_level = '低'
                        if max_share > 0.7:
                            risk_score += 30
                            concentration_level = '高'
                            risks.append({
                                '风险类型': '平台集中度风险',
                                '风险描述': f"平台 '{top_platform}' 占比 {round(max_share * 100, 2)}%，过度依赖单一平台",
                                '风险等级': '高',
                                '涉及金额': round(float(platform_amount[top_platform]), 2)
                            })
                            suggestions.append(f"平台 '{top_platform}' 占比过高，建议拓展其他销售渠道分散风险")
                        elif max_share > 0.5:
                            risk_score += 15
                            concentration_level = '中'
                            risks.append({
                                '风险类型': '平台集中度风险',
                                '风险描述': f"平台 '{top_platform}' 占比 {round(max_share * 100, 2)}%，集中度偏高",
                                '风险等级': '中',
                                '涉及金额': round(float(platform_amount[top_platform]), 2)
                            })
                            suggestions.append(f"建议适度拓展其他平台，降低对 '{top_platform}' 的依赖")
            except Exception as e:
                print(f"[SmartDiagnosis] 平台集中度分析异常: {str(e)}")

            # ---- 2. 退款波动风险 ----
            try:
                if '订单时间' in df.columns and df['订单时间'].notna().any() and '退款金额' in df.columns:
                    df_time = df.dropna(subset=['订单时间']).copy()
                    if len(df_time) > 0:
                        df_time['月份'] = df_time['订单时间'].dt.to_period('M')
                        monthly_refund = df_time.groupby('月份').agg({
                            '订单金额': 'sum',
                            '退款金额': 'sum'
                        })
                        monthly_refund['退款率'] = np.where(
                            monthly_refund['订单金额'] > 0,
                            monthly_refund['退款金额'] / monthly_refund['订单金额'],
                            0
                        )

                        if len(monthly_refund) >= 2:
                            refund_rates = monthly_refund['退款率'].values
                            avg_refund_rate = refund_rates.mean()
                            max_refund_rate = refund_rates.max()
                            refund_std = refund_rates.std()

                            # 检查退款率波动
                            if avg_refund_rate > 0 and refund_std / avg_refund_rate > 0.5:
                                risk_score += 20
                                risks.append({
                                    '风险类型': '退款波动风险',
                                    '风险描述': f"各月退款率波动较大，标准差率 {round(refund_std / avg_refund_rate * 100, 2)}%，"
                                               f"平均退款率 {round(avg_refund_rate * 100, 2)}%，最高 {round(max_refund_rate * 100, 2)}%",
                                    '风险等级': '中',
                                    '涉及金额': round(float(monthly_refund['退款金额'].sum()), 2)
                                })
                                suggestions.append("退款率波动较大，建议关注退款原因，稳定产品质量和物流服务")

                            # 检查整体退款率是否过高
                            total_refund_rate = df['退款金额'].sum() / df['订单金额'].sum() if df['订单金额'].sum() > 0 else 0
                            if total_refund_rate > 0.15:
                                risk_score += 20
                                risks.append({
                                    '风险类型': '整体高退款率',
                                    '风险描述': f"整体退款率 {round(total_refund_rate * 100, 2)}%，超过15%警戒线",
                                    '风险等级': '高',
                                    '涉及金额': round(float(df['退款金额'].sum()), 2)
                                })
                                suggestions.append("整体退款率偏高，建议深入分析退款原因，改善产品和服务")
            except Exception as e:
                print(f"[SmartDiagnosis] 退款波动分析异常: {str(e)}")

            # ---- 3. 币种风险（多币种汇率波动） ----
            try:
                if '币种' in df.columns and df['币种'].notna().any():
                    currency_counts = df.groupby('币种')['订单金额'].sum()
                    if len(currency_counts) > 1:
                        total = currency_counts.sum()
                        currency_share = currency_counts / total
                        foreign_currencies = [c for c in currency_share.index if c != 'CNY' and c != '人民币']

                        if foreign_currencies:
                            foreign_total = sum(currency_share[c] for c in foreign_currencies if c in currency_share.index)
                            if foreign_total > 0.3:
                                risk_score += 15
                                risks.append({
                                    '风险类型': '汇率波动风险',
                                    '风险描述': f"外币订单占比 {round(foreign_total * 100, 2)}%，存在汇率波动风险",
                                    '风险等级': '中',
                                    '涉及币种': foreign_currencies,
                                    '涉及金额': round(float(total * foreign_total), 2)
                                })
                                suggestions.append("外币占比较高，建议关注汇率走势，考虑使用外汇避险工具")
            except Exception as e:
                print(f"[SmartDiagnosis] 币种风险分析异常: {str(e)}")

            # ---- 4. 账期/回款分析 ----
            try:
                if '平台' in df.columns and df['平台'].notna().any():
                    platform_actual_rate = df.groupby('平台').agg({
                        '订单金额': 'sum',
                        '实际到账': 'sum'
                    })
                    platform_actual_rate['到账率'] = np.where(
                        platform_actual_rate['订单金额'] > 0,
                        platform_actual_rate['实际到账'] / platform_actual_rate['订单金额'],
                        0
                    )

                    low_arrival = platform_actual_rate[platform_actual_rate['到账率'] < 0.8]
                    if not low_arrival.empty:
                        for platform, row in low_arrival.iterrows():
                            risk_score += 10
                            risks.append({
                                '风险类型': '到账率偏低',
                                '风险描述': f"平台 '{platform}' 到账率 {round(row['到账率'] * 100, 2)}%，低于80%",
                                '风险等级': '中',
                                '涉及金额': round(float(row['订单金额'] - row['实际到账']), 2)
                            })
                        suggestions.append("部分平台到账率偏低，建议核实账期和费用扣除情况")
            except Exception as e:
                print(f"[SmartDiagnosis] 账期分析异常: {str(e)}")

            # ---- 5. 订单趋势风险（近期订单量下滑） ----
            try:
                if '订单时间' in df.columns and df['订单时间'].notna().any():
                    df_time = df.dropna(subset=['订单时间']).copy()
                    if len(df_time) > 10:
                        df_time['周'] = df_time['订单时间'].dt.to_period('W')
                        weekly_orders = df_time.groupby('周')['订单金额'].sum()

                        if len(weekly_orders) >= 4:
                            # 最近两周与之前两周对比
                            recent_avg = weekly_orders.tail(2).mean()
                            earlier_avg = weekly_orders.head(-2).tail(2).mean() if len(weekly_orders) > 4 else weekly_orders.head(2).mean()

                            if earlier_avg > 0 and recent_avg < earlier_avg * 0.7:
                                decline_rate = (1 - recent_avg / earlier_avg) * 100
                                risk_score += 25
                                risks.append({
                                    '风险类型': '订单下滑风险',
                                    '风险描述': f"近期订单金额下滑 {round(decline_rate, 2)}%，从周均 {round(earlier_avg, 2)} 降至 {round(recent_avg, 2)}",
                                    '风险等级': '高',
                                    '涉及金额': round(float(earlier_avg - recent_avg), 2)
                                })
                                suggestions.append("订单金额明显下滑，建议排查原因（平台政策、竞争、季节性等）")
            except Exception as e:
                print(f"[SmartDiagnosis] 订单趋势分析异常: {str(e)}")

            # 确定整体风险等级
            if risk_score >= 60:
                overall_level = '高风险'
            elif risk_score >= 30:
                overall_level = '中风险'
            elif risk_score > 0:
                overall_level = '低风险'
            else:
                overall_level = '无风险'

            # 按风险等级排序
            level_order = {'高': 0, '中': 1, '低': 2}
            risks.sort(key=lambda x: level_order.get(x['风险等级'], 3))

            # 添加通用建议
            if risks:
                suggestions.append("建议建立现金流监控机制，定期评估风险并制定应急预案")
            else:
                suggestions.append("当前现金流状况良好，继续保持监控")

            return {
                '风险等级': overall_level,
                '风险评分': risk_score,
                '风险项列表': risks,
                '建议': suggestions
            }

        except Exception as e:
            print(f"[SmartDiagnosis] 现金流风险分析异常: {str(e)}")
            return self._empty_cashflow_result()


# ============ 便捷函数 ============

def run_diagnosis(df):
    """
    便捷函数：一键运行完整诊断

    参数:
        df: pandas DataFrame 订单数据

    返回:
        dict: 完整诊断报告
    """
    try:
        diagnosis = SmartDiagnosis(df)
        return diagnosis.run_full_diagnosis()
    except Exception as e:
        print(f"[run_diagnosis] 诊断异常: {str(e)}")
        return {
            '诊断时间': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            '数据状态': f'诊断异常: {str(e)}',
            '订单总数': 0,
            '异常订单': {
                '异常订单数': 0,
                '异常订单列表': [],
                '异常类型统计': {}
            },
            '利润黑洞': {
                '黑洞列表': [],
                '影响金额': 0,
                '建议': []
            },
            '现金流风险': {
                '风险等级': '诊断异常',
                '风险项列表': [],
                '建议': []
            }
        }


# ============ 测试代码 ============

if __name__ == '__main__':
    print("=" * 60)
    print("跨境财务智能诊断模块 - 测试")
    print("=" * 60)

    # 构造测试数据
    test_data = {
        '订单号': ['ORD001', 'ORD002', 'ORD003', 'ORD004', 'ORD005',
                   'ORD006', 'ORD007', 'ORD008', 'ORD009', 'ORD010'],
        '平台': ['Amazon', 'Amazon', 'eBay', 'Shopify', 'Shopee',
                'Amazon', 'eBay', 'Shopify', 'Shopee', 'Amazon'],
        '商品名称': ['无线耳机', '手机壳', '蓝牙耳机', '数据线', '充电器',
                    '无线耳机', '手机壳', '蓝牙耳机', '数据线', '充电器'],
        'SKU': ['SKU001', 'SKU002', 'SKU003', 'SKU004', 'SKU005',
                'SKU001', 'SKU002', 'SKU003', 'SKU004', 'SKU005'],
        '数量': [2, 5, 1, 3, 1, 1, 2, 4, 2, 1],
        '订单金额': [299.00, 49.90, 199.00, 89.70, 129.00,
                     149.50, 19.98, 796.00, 59.80, 129.00],
        '佣金': [45.00, 7.50, 20.00, 9.00, 15.00,
                 22.50, 3.00, 80.00, 6.00, 15.00],
        '手续费': [5.00, 1.00, 3.00, 2.00, 2.50,
                   2.50, 0.50, 12.00, 1.50, 2.50],
        '运费': [30.00, 15.00, 25.00, 20.00, 18.00,
                 15.00, 10.00, 40.00, 15.00, 18.00],
        '实际到账': [219.00, 26.40, 151.00, 58.70, 93.50,
                      109.50, 6.48, 664.00, 37.30, 93.50],
        '退款金额': [0, 0, 0, 0, 129.00,
                      0, 0, 0, 0, 0],
        '交易状态': ['已完成', '已完成', '已完成', '已完成', '已退款',
                    '已完成', '已完成', '已完成', '已完成', '已完成'],
        '币种': ['USD', 'USD', 'USD', 'CNY', 'SGD',
                'USD', 'USD', 'CNY', 'SGD', 'USD'],
        '订单时间': ['2026-01-15', '2026-01-20', '2026-02-01', '2026-02-10', '2026-02-15',
                    '2026-03-01', '2026-03-05', '2026-03-10', '2026-03-15', '2026-03-20']
    }

    test_df = pd.DataFrame(test_data)

    print(f"\n测试数据: {len(test_df)} 条订单")
    print("-" * 60)

    # 测试初始化
    diagnosis = SmartDiagnosis(test_df)
    print(f"初始化状态: {'成功' if diagnosis.is_valid else '失败'}")
    print(f"数据行数: {len(diagnosis.df)}")

    # 测试完整诊断
    print("\n" + "=" * 60)
    print("完整诊断报告")
    print("=" * 60)

    report = diagnosis.run_full_diagnosis()
    print(f"诊断时间: {report['诊断时间']}")
    print(f"数据状态: {report['数据状态']}")
    print(f"订单总数: {report['订单总数']}")
    print(f"总订单金额: {report['总订单金额']}")
    print(f"总实际到账: {report['总实际到账']}")
    print(f"总利润: {report['总利润']}")
    print(f"平均利润率: {report['平均利润率']}%")

    # 异常订单
    print("\n--- 异常订单 ---")
    anomaly = report['异常订单']
    print(f"异常订单数: {anomaly['异常订单数']}")
    print(f"异常类型统计: {anomaly['异常类型统计']}")
    for a in anomaly['异常订单列表'][:3]:
        print(f"  [{a['严重程度']}] {a['异常类型']}: {a['订单号']} - {a['异常描述']}")

    # 利润黑洞
    print("\n--- 利润黑洞 ---")
    blackhole = report['利润黑洞']
    print(f"黑洞数量: {len(blackhole['黑洞列表'])}")
    print(f"影响金额: {blackhole['影响金额']}")
    for b in blackhole['黑洞列表']:
        print(f"  [{b['严重程度']}] {b['黑洞类型']}: {b['对象']} (影响: {b['影响金额']})")

    # 现金流风险
    print("\n--- 现金流风险 ---")
    cashflow = report['现金流风险']
    print(f"风险等级: {cashflow['风险等级']}")
    print(f"风险评分: {cashflow.get('风险评分', 'N/A')}")
    print(f"风险项数量: {len(cashflow['风险项列表'])}")
    for r in cashflow['风险项列表']:
        print(f"  [{r['风险等级']}] {r['风险类型']}: {r['风险描述']}")

    # 测试空数据
    print("\n" + "=" * 60)
    print("空数据测试")
    print("=" * 60)
    empty_diagnosis = SmartDiagnosis(pd.DataFrame())
    empty_report = empty_diagnosis.run_full_diagnosis()
    print(f"空数据诊断状态: {empty_report['数据状态']}")
    print(f"空数据异常订单数: {empty_report['异常订单']['异常订单数']}")

    # 测试None
    print("\nNone 数据测试")
    none_diagnosis = SmartDiagnosis(None)
    none_report = none_diagnosis.run_full_diagnosis()
    print(f"None诊断状态: {none_report['数据状态']}")

    print("\n" + "=" * 60)
    print("所有测试完成！")
    print("=" * 60)
