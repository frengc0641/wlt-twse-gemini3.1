#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Wavelet JSON Generator - TWSE Version
小波數據文字化產生器 - 台股 JSON 版本

功能:
- 讀取 TWSE CSV 數據
- 產生每日小波價格能量 JSON (0-255 量化)
- 產生每日小波成交量能量 JSON (0-255 量化)
- 輸出至 d:\\aiproject\\wlt-twse\\2wlt\\json\\p\\ 與 \\v\\
"""

import os
import sys
import json
import hashlib
from datetime import datetime, timedelta
import numpy as np
import pandas as pd

# Add wavelet module path
WAVELET_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            'stock-wavelet-strategy', 'src', 'wavelet')
sys.path.insert(0, WAVELET_PATH)

try:
    import m_wavelet
    wavelet = m_wavelet.Morlet
except ImportError:
    print(f"[錯誤] 找不到小波模組: {WAVELET_PATH}")
    sys.exit(1)

# 設定
WORKSPACE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = r'Z:\nu\n2tain_week_release\csv\TWSE_pre.csv'
# 直接指向 2wlt 目錄
JSON_BASE_DIR = os.path.join(WORKSPACE, '2wlt', 'json')
P_JSON_DIR = os.path.join(JSON_BASE_DIR, 'p')
V_JSON_DIR = os.path.join(JSON_BASE_DIR, 'v')

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def quantize_energy(pwr):
    """將能量矩陣量化為 0-255"""
    min_val = np.min(pwr)
    max_val = np.max(pwr)
    if max_val == min_val:
        return np.zeros(pwr.shape, dtype=int).tolist()
    
    # Min-Max Scaling to 0-255
    quantized = (pwr - min_val) / (max_val - min_val) * 255
    return quantized.astype(int).tolist()

def load_csv_data(csvpath):
    data = {}
    try:
        df = pd.read_csv(csvpath, header=None, dtype={0: str})
    except Exception as e:
        print(f"  [錯誤] 無法讀取 CSV: {e}")
        return {}

    for idx, row in df.iterrows():
        try:
            date_str = str(row[0])
            daydate = None
            for fmt in ['%Y-%m-%d', '%Y/%m/%d', '%Y%m%d']:
                try:
                    daydate = datetime.strptime(date_str, fmt)
                    break
                except ValueError:
                    continue
            if daydate is None: continue
            close_price = float(row[4])
            volume = int(row[6]) if pd.notna(row[6]) else 1
            if volume <= 0: volume = 1
            data[daydate] = [close_price, volume]
        except:
            continue
    return data

def compute_wavelet_json(rawdata, target_date, mode='p', lookback=65):
    """
    mode: 'p' for price, 'v' for volume
    """
    sorted_dates = sorted(rawdata.keys())
    try:
        idx = sorted_dates.index(target_date)
    except ValueError:
        return None

    start_idx = max(0, idx - lookback + 1)
    window_dates = sorted_dates[start_idx:idx + 1]
    if len(window_dates) < 10: return None

    closes = [rawdata[d][0] for d in window_dates]
    volumes = [rawdata[d][1] for d in window_dates]

    # 小波計算用的序列
    if mode == 'p':
        log_vals = [np.log(c) for c in closes]
    else:
        log_vals = [np.log(v if v > 0 else 1) for v in volumes]

    log_return = [log_vals[i+1] - log_vals[i] for i in range(len(log_vals) - 1)]
    
    if len(log_return) < 10: return None

    scaling = "log"
    notes = 64
    np_log_return = np.array(log_return)
    wavedays = len(log_return)
    wavelong = 32
    maxscale = (wavedays - (wavedays % wavelong)) / wavelong
    if maxscale < 1: maxscale = 1

    cw = wavelet(np_log_return, maxscale, notes, scaling=scaling)
    scales = cw.getscales()
    pwr = cw.getpower()
    y_periods = cw.fourierwl * scales

    # 建立回傳 JSON 內容
    result = {
        'date': target_date.strftime('%Y%m%d'),
        'symbol': 'twse',
        'type': 'price' if mode == 'p' else 'volume',
        'scales': y_periods.tolist(),
        'energy_matrix': quantize_energy(pwr)
    }

    # 根據需求添加序列數據
    if mode == 'v':
        # 成交量 JSON 內放入收盤價作為參考
        result['prices'] = closes[1:]
    
    return result

def process_twse(force=False, recent_days=30):
    print(f"開始處理台股小波 JSON 產生...")
    ensure_dir(P_JSON_DIR)
    ensure_dir(V_JSON_DIR)

    rawdata = load_csv_data(CSV_PATH)
    if not rawdata: return
    
    sorted_dates = sorted(rawdata.keys())
    
    if force:
        start_date = sorted_dates[0]
    else:
        start_date = sorted_dates[-1] - timedelta(days=recent_days)
    
    count_p = 0
    count_v = 0
    skip_p = 0
    skip_v = 0
    
    for date in sorted_dates:
        if date < start_date: continue
        
        date_str = date.strftime('%Y%m%d')
        p_file = os.path.join(P_JSON_DIR, f'wlt_p_twse_0_{date_str}.json')
        v_file = os.path.join(V_JSON_DIR, f'wlt_v_twse_0_{date_str}.json')
        
        # Price JSON
        if force or not os.path.exists(p_file):
            res_p = compute_wavelet_json(rawdata, date, mode='p')
            if res_p:
                with open(p_file, 'w', encoding='utf-8') as f:
                    json.dump(res_p, f, ensure_ascii=False)
                count_p += 1
        else:
            skip_p += 1
        
        # Volume JSON
        if force or not os.path.exists(v_file):
            res_v = compute_wavelet_json(rawdata, date, mode='v')
            if res_v:
                with open(v_file, 'w', encoding='utf-8') as f:
                    json.dump(res_v, f, ensure_ascii=False)
                count_v += 1
        else:
            skip_v += 1
                
        if (count_p + count_v) % 20 == 0 and (count_p + count_v) > 0:
            print(f"  已產生 {count_p} 個價格 JSON, {count_v} 個成交量 JSON...")

    print(f"完成！")
    print(f"  - 價格 JSON: 新增 {count_p} 個, 略過 {skip_p} 個")
    print(f"  - 成交量 JSON: 新增 {count_v} 個, 略過 {skip_v} 個")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--force', action='store_true', help='強制重新產生所有 JSON')
    parser.add_argument('--recent', type=int, default=30, help='產生最近 N 天的數據')
    args = parser.parse_args()
    
    process_twse(force=args.force, recent_days=args.recent)
