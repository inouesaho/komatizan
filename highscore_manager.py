#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ハイスコア管理モジュール

小町算ゲームのハイスコアを管理するモジュールです。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional, Tuple


class HighscoreManager:
    """ハイスコアを管理するクラスです。"""
    
    def __init__(self, filename: str = "highscores.json"):
        """初期化を行います。
        
        Parameters:
            filename: ハイスコアを保存するファイル名です。
        """
        self.filename = filename
        self.highscores = self.load_highscores()
        self.max_entries = 5  # 各ランキングの最大エントリ数です。
    
    def load_highscores(self) -> Dict:
        """ハイスコアをファイルから読み込みます。
        
        Returns:
            Dict: ハイスコアデータです。
        """
        if not os.path.exists(self.filename):
            return self.get_empty_highscores()
        
        try:
            with open(self.filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # 必要なキーが存在しない場合は追加します
                empty = self.get_empty_highscores()
                for key in empty:
                    if key not in data:
                        data[key] = []
                return data
        except (json.JSONDecodeError, IOError):
            return self.get_empty_highscores()
    
    def get_empty_highscores(self) -> Dict:
        """空のハイスコア辞書を返します。
        
        Returns:
            Dict: 空のハイスコアデータです。
        """
        difficulties = ['easy', 'medium', 'hard']
        question_counts = [5, 10, 20]
        highscores = {}
        
        for difficulty in difficulties:
            for count in question_counts:
                key = f"{difficulty}_{count}"
                highscores[key] = []
        
        return highscores
    
    def save_highscores(self):
        """ハイスコアをファイルに保存します。"""
        try:
            with open(self.filename, 'w', encoding='utf-8') as f:
                json.dump(self.highscores, f, ensure_ascii=False, indent=2)
        except IOError as e:
            print(f"ハイスコアの保存に失敗しました: {e}")
    
    def add_score(self, difficulty: str, question_count: int, total_time: float) -> Optional[int]:
        """スコアを追加します。
        
        Parameters:
            difficulty: 難易度です。
            question_count: 問題数です。
            total_time: 合計時間（ペナルティ込み）です。
        
        Returns:
            Optional[int]: ランクイン順位（1-5）、ランクインしない場合は None です。
        """
        key = f"{difficulty}_{question_count}"
        if key not in self.highscores:
            return None
        
        date_str = datetime.now().strftime("%Y/%m/%d")
        new_entry = {
            "time": total_time,
            "date": date_str
        }
        
        # 現在のランキングに追加してソートします
        entries = self.highscores[key].copy()
        entries.append(new_entry)
        entries.sort(key=lambda x: x['time'])
        
        # 新しいエントリの順位を確認します
        rank = None
        for i, entry in enumerate(entries):
            if entry == new_entry:
                rank = i + 1
                break
        
        # 上位5件のみ保持します
        self.highscores[key] = entries[:self.max_entries]
        self.save_highscores()
        
        # ランクインした場合のみ順位を返します
        if rank and rank <= self.max_entries:
            return rank
        return None
    
    def get_ranking(self, difficulty: str, question_count: int) -> List[Dict]:
        """指定された難易度と問題数のランキングを取得します。
        
        Parameters:
            difficulty: 難易度です。
            question_count: 問題数です。
        
        Returns:
            List[Dict]: ランキングデータです。
        """
        key = f"{difficulty}_{question_count}"
        return self.highscores.get(key, [])
    
    def format_time(self, seconds: float) -> str:
        """秒数を見やすい形式にフォーマットします。
        
        Parameters:
            seconds: 秒数です。
        
        Returns:
            str: フォーマットされた時間文字列です。
        """
        if seconds >= 60:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}分{secs}秒"
        else:
            return f"{seconds:.1f}秒"
    
    def display_ranking(self, difficulty: str, question_count: int, highlight_rank: Optional[int] = None):
        """ランキングを表示します。
        
        Parameters:
            difficulty: 難易度です。
            question_count: 問題数です。
            highlight_rank: ハイライトする順位です。
        """
        difficulty_names = {
            'easy': '簡単',
            'medium': '普通',
            'hard': '難しい'
        }
        
        print(f"\n=== ハイスコア（{difficulty_names.get(difficulty, difficulty)}・{question_count}問）===")
        
        ranking = self.get_ranking(difficulty, question_count)
        
        if not ranking:
            print("まだ記録がありません。")
        else:
            for i, entry in enumerate(ranking, 1):
                time_str = self.format_time(entry['time'])
                date_str = entry['date']
                
                if highlight_rank and i == highlight_rank:
                    print(f"{i}位: {time_str} - {date_str} ← NEW!")
                else:
                    print(f"{i}位: {time_str} - {date_str}")
    
    def clear_ranking(self, difficulty: Optional[str] = None, question_count: Optional[int] = None):
        """ランキングをクリアします。
        
        Parameters:
            difficulty: 難易度です。None の場合は全てクリアします。
            question_count: 問題数です。
        """
        if difficulty is None:
            # 全てクリアします
            self.highscores = self.get_empty_highscores()
            print("すべてのハイスコアをクリアしました。")
        else:
            key = f"{difficulty}_{question_count}"
            if key in self.highscores:
                self.highscores[key] = []
                difficulty_names = {
                    'easy': '簡単',
                    'medium': '普通',
                    'hard': '難しい'
                }
                print(f"{difficulty_names.get(difficulty, difficulty)}・{question_count}問のハイスコアをクリアしました。")
        
        self.save_highscores()
    
    def delete_specific_score(self, difficulty: str, question_count: int, rank: int) -> bool:
        """特定の順位のスコアを削除します。
        
        Parameters:
            difficulty: 難易度です。
            question_count: 問題数です。
            rank: 削除する順位（1-5）です。
        
        Returns:
            bool: 削除に成功した場合 True です。
        """
        key = f"{difficulty}_{question_count}"
        if key not in self.highscores:
            return False
        
        ranking = self.highscores[key]
        if 1 <= rank <= len(ranking):
            deleted_entry = ranking.pop(rank - 1)
            self.save_highscores()
            print(f"{rank}位の記録（{self.format_time(deleted_entry['time'])} - {deleted_entry['date']}）を削除しました。")
            return True
        
        return False
    
    def show_all_rankings(self):
        """すべてのランキングの概要を表示します。"""
        difficulties = [('easy', '簡単'), ('medium', '普通'), ('hard', '難しい')]
        question_counts = [5, 10, 20]
        
        print("\n=== 全ランキング概要 ===")
        for diff_key, diff_name in difficulties:
            print(f"\n【{diff_name}】")
            for count in question_counts:
                ranking = self.get_ranking(diff_key, count)
                if ranking:
                    best_time = self.format_time(ranking[0]['time'])
                    print(f"  {count}問: {len(ranking)}件の記録（最速: {best_time}）")
                else:
                    print(f"  {count}問: 記録なし")
