#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小町算問題出題プログラム

1から9までの数字を1回ずつ使った小町算の問題を生成し、ユーザーの回答を判定するプログラムです。
"""

import random
import time
from typing import Dict, List, Tuple
from highscore_manager import HighscoreManager


class KomatizanQuiz:
    """小町算の問題出題を行うクラスです。"""
    
    def __init__(self):
        """初期化を行います。"""
        self.score = 0
        self.total_questions = 0
        self.allowed_operators = ["+", "-"]  # デフォルトは加減算のみを許可します。
        self.question_types = ["komatizan"]
        self.difficulty = "easy"  # easy: 3個の演算子、medium: 5個の演算子、hard: 8個の演算子です。
        self.num_operators_map = {
            "easy": 3,
            "medium": 5, 
            "hard": 8
        }
        self.total_time = 0.0  # 全問題の合計回答時間を記録します。
        self.total_penalty_time = 0.0  # 全問題の合計ペナルティ時間を記録します。
        self.question_stats = []  # 各問題の詳細統計を記録します。
        
        # ペナルティ設定（後で変更しやすいように）
        self.PENALTY_ONE_HINT = 30  # 1個のヒント使用時（秒）
        self.PENALTY_MULTIPLE_HINTS = 180  # 2個以上のヒント使用時（秒）
        self.HINTS_INTERVAL = 5  # 何回間違えたらヒントを出すか
        
        # ハイスコアマネージャーを初期化します
        self.highscore_manager = HighscoreManager()
    
    def generate_addition_question(self) -> Tuple[str, int]:
        """足し算の問題を生成します。
        
        Returns:
            Tuple[str, int]: 問題文と正解のタプルです。
        """
        a = random.randint(1, 100)
        b = random.randint(1, 100)
        question = f"{a} + {b} = ?"
        answer = a + b
        return question, answer
    
    def generate_subtraction_question(self) -> Tuple[str, int]:
        """引き算の問題を生成します。
        
        Returns:
            Tuple[str, int]: 問題文と正解のタプルです。
        """
        a = random.randint(1, 100)
        b = random.randint(1, a)  # 負の数にならないようにします
        question = f"{a} - {b} = ?"
        answer = a - b
        return question, answer
    
    def generate_multiplication_question(self) -> Tuple[str, int]:
        """掛け算の問題を生成します。
        
        Returns:
            Tuple[str, int]: 問題文と正解のタプルです。
        """
        a = random.randint(1, 20)
        b = random.randint(1, 20)
        question = f"{a} × {b} = ?"
        answer = a * b
        return question, answer
    
    def generate_division_question(self) -> Tuple[str, int]:
        """割り算の問題を生成します。
        
        Returns:
            Tuple[str, int]: 問題文と正解のタプルです。
        """
        b = random.randint(2, 20)
        answer = random.randint(1, 20)
        a = b * answer  # 割り切れる数にします
        question = f"{a} ÷ {b} = ?"
        return question, answer
    
    def generate_komatizan_question(self) -> Tuple[str, int, str, List[int]]:
        """小町算の問題を生成します。
        
        Returns:
            Tuple[str, int, str, List[int]]: 出題テキスト、目標値、正解の演算子列、使用する数字のリストのタプルです。
        """
        num_ops = self.num_operators_map[self.difficulty]
        num_digits = num_ops + 1
        
        # 1～9から必要な個数だけランダムに選びます
        all_digits = list(range(1, 10))
        random.shuffle(all_digits)
        digits = sorted(all_digits[:num_digits])  # 選んだ数字を昇順にソートします
        
        # 全部同じ演算子は避けます
        banned_patterns = {
            "+" * num_ops,
            "-" * num_ops
        }
        
        while True:
            ops = "".join(random.choice(self.allowed_operators) for _ in range(num_ops))
            if ops in banned_patterns:
                continue
            target = self._evaluate_ops(digits, ops)
            # 難易度に応じて目標値の範囲を調整します
            if self.difficulty == "easy":
                valid_range = (-30, 30)
            elif self.difficulty == "medium":
                valid_range = (-60, 60)
            else:
                valid_range = (-200, 200)
            
            if target is not None and valid_range[0] <= target <= valid_range[1]:
                break
        
        question = " ? ".join(str(d) for d in digits) + f" = {target}"
        return question, target, ops, digits

    def _evaluate_ops(self, digits: List[int], ops: str) -> int:
        """演算子列で数字の式を評価します。
        
        Parameters:
            digits: 使用する数字のリストです。
            ops: 演算子列です。
        
        Returns:
            int: 評価結果です。無効な演算子が含まれる場合は None を返します。
        """
        if len(ops) != len(digits) - 1:
            return None
        allowed = set(self.allowed_operators)
        if any(ch not in allowed for ch in ops):
            return None
        # 加減算のみのため左から順に計算します
        value = digits[0]
        for i, op in enumerate(ops, start=1):
            if op == "+":
                value += digits[i]
            elif op == "-":
                value -= digits[i]
            else:
                return None
        return value
    
    def generate_question(self) -> Tuple[str, int, str, List[int]]:
        """小町算の出題を生成します。
        
        Returns:
            Tuple[str, int, str, List[int]]: 出題テキスト、目標値、正解の演算子列、使用する数字のリストのタプルです。
        """
        return self.generate_komatizan_question()
    
    def get_hint_message(self, solution_ops: str, hints_count: int) -> str:
        """ヒントメッセージを生成します。
        
        Parameters:
            solution_ops: 正解の演算子列です。
            hints_count: 表示するヒントの数です。
            
        Returns:
            str: ヒントメッセージです。
        """
        if hints_count <= 0:
            return ""
        
        hints_to_show = min(hints_count, len(solution_ops))
        hint_parts = []
        
        for i in range(hints_to_show):
            hint_parts.append(f"{i+1}番目は {solution_ops[i]}")
        
        return "💡 ヒント: " + "、".join(hint_parts) + " です"
    
    def get_user_operators(self, num_ops: int, attempt_num: int = 1, solution_ops: str = "") -> str:
        """ユーザーから演算子列を取得します。
        
        Parameters:
            num_ops: 必要な演算子の個数です。
            attempt_num: 現在の挑戦回数です。
            solution_ops: 正解の演算子列（ヒント表示用）です。
            
        Returns:
            str: ユーザーの入力した演算子列です。
        """
        # ヒントを表示するかどうか判定します
        hints_count = (attempt_num - 1) // self.HINTS_INTERVAL
        if hints_count > 0 and solution_ops:
            hint_msg = self.get_hint_message(solution_ops, hints_count)
            if hint_msg:
                print(hint_msg)
        
        example = "".join(random.choice(self.allowed_operators) for _ in range(num_ops))
        prompt = f"演算子を {num_ops} 文字で入力してください ({'、'.join(self.allowed_operators)} のみ)。例: {example}\n> "
        while True:
            user_input = input(prompt).strip()
            # 全角記号の簡易対応とスペース除去
            user_input = user_input.replace("＋", "+").replace("－", "-").replace(" ", "")
            if len(user_input) != num_ops:
                print(f"{num_ops} 文字で入力してください。")
                continue
            if any(ch not in set(self.allowed_operators) for ch in user_input):
                print(f"使用できる演算子は {'、'.join(self.allowed_operators)} のみです。")
                continue
            return user_input
    
    def check_answer(self, user_ops: str, target: int, digits: List[int]) -> bool:
        """回答をチェックします。
        
        Parameters:
            user_ops: ユーザーが入力した演算子列です。
            target: 目標値です。
            digits: 使用する数字のリストです。
        
        Returns:
            bool: 目標値に一致する場合 True です。
        """
        value = self._evaluate_ops(digits, user_ops)
        return value == target
    

    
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
    
    def run_quiz(self, num_questions: int = 10):
        """クイズを実行します。
        
        Parameters:
            num_questions: 問題数です。
        """
        print("=== 小町算問題出題プログラム ===")
        
        # 難易度レベルの説明を表示します
        difficulty_info = {
            "easy": "簡単（4つの数字、3個の演算子）",
            "medium": "普通（6つの数字、5個の演算子）",
            "hard": "難しい（9つの数字、8個の演算子）"
        }
        print(f"現在の難易度: {difficulty_info[self.difficulty]}")
        print(f"{num_questions} 問の小町算に挑戦してください。")
        print("間違えた問題は正解するまで解き直しになります。")
        print("5回間違えるごとにヒントが1つずつ表示されます。")
        print("準備ができたら Enter キーを押してください。")
        input()
        
        for i in range(num_questions):
            print(f"\n問題 {i + 1}/{num_questions}")
            question, target, solution_ops, digits = self.generate_question()
            print(question)
            
            num_ops = len(digits) - 1
            example = "".join(random.choice(self.allowed_operators) for _ in range(num_ops))
            print(f"使える演算子: {'、'.join(self.allowed_operators)}。{num_ops} 文字で入力してください。例: {example}")
            
            start_time = time.time()
            attempt_count = 0
            hints_used = 0
            is_correct = False
            
            # 正解するまで繰り返します
            while not is_correct:
                attempt_count += 1
                
                # ヒントの数を計算します
                current_hints = (attempt_count - 1) // self.HINTS_INTERVAL
                if current_hints > hints_used:
                    hints_used = current_hints
                
                user_ops = self.get_user_operators(num_ops, attempt_count, solution_ops)
                is_correct = self.check_answer(user_ops, target, digits)
                
                if is_correct:
                    print(f"正解です！🎉（{attempt_count}回目で正解）")
                    self.score += 1
                else:
                    print(f"不正解です。もう一度挑戦してください。(挑戦回数: {attempt_count}回)")
            
            end_time = time.time()
            elapsed_time = end_time - start_time
            
            # ペナルティ時間を計算します
            penalty_time = 0
            if hints_used == 1:
                penalty_time = self.PENALTY_ONE_HINT
            elif hints_used >= 2:
                penalty_time = self.PENALTY_MULTIPLE_HINTS
            
            # 時間を記録します
            self.total_time += elapsed_time
            self.total_penalty_time += penalty_time
            
            # 問題の統計情報を保存します
            question_stat = {
                'problem_num': i + 1,
                'attempts': attempt_count,
                'hints_used': hints_used,
                'actual_time': elapsed_time,
                'penalty_time': penalty_time,
                'total_time': elapsed_time + penalty_time
            }
            self.question_stats.append(question_stat)
            
            # 回答時間を表示します
            if penalty_time > 0:
                print(f"回答時間: {self.format_time(elapsed_time)} + {self.format_time(penalty_time)} = {self.format_time(elapsed_time + penalty_time)}（ヒント{hints_used}個使用）")
            else:
                print(f"回答時間: {self.format_time(elapsed_time)}（ペナルティなし）")
            
            self.total_questions += 1
            print(f"現在のスコア: {self.score}/{self.total_questions}")
            print("-" * 30)
        
        self.show_final_result(num_questions)
    
    def show_final_result(self, num_questions: int):
        """最終結果を表示します。
        
        Parameters:
            num_questions: プレイした問題数です。
        """
        print("\n=== 最終結果 ===")
        print(f"正解数: {self.score}/{self.total_questions}")
        
        if self.total_questions > 0:
            accuracy = (self.score / self.total_questions) * 100
            print(f"正答率: {accuracy:.1f}%")
            
            # 時間の詳細を表示します
            print("\n【時間の詳細】")
            for stat in self.question_stats:
                problem_num = stat['problem_num']
                actual_time = stat['actual_time']
                penalty_time = stat['penalty_time']
                hints_used = stat['hints_used']
                
                if penalty_time > 0:
                    if hints_used == 1:
                        hint_info = "（ヒント1個）"
                    elif hints_used >= len(stat.get('solution', '')) if 'solution' in stat else hints_used >= 2:
                        hint_info = "（全ヒント）"
                    else:
                        hint_info = f"（ヒント{hints_used}個）"
                    print(f"問題{problem_num}: {self.format_time(actual_time)} + {self.format_time(penalty_time)} = {self.format_time(actual_time + penalty_time)}{hint_info}")
                else:
                    print(f"問題{problem_num}: {self.format_time(actual_time)}（ペナルティなし）")
            
            # 合計時間を表示します
            total_with_penalty = self.total_time + self.total_penalty_time
            print(f"\n合計時間: {self.format_time(self.total_time)} + {self.format_time(self.total_penalty_time)} = {self.format_time(total_with_penalty)}")
            
            # 平均回答時間を計算して表示します（ペナルティ込み）
            average_time = total_with_penalty / self.total_questions
            print(f"平均回答時間: {self.format_time(average_time)}/問")
            
            # 全問正解なので、メッセージは常に最高評価にします
            print("\n全問正解です！素晴らしいです！🏆")
            
            # ハイスコアをチェックします
            rank = self.highscore_manager.add_score(self.difficulty, num_questions, total_with_penalty)
            if rank:
                print(f"\n🎉 新記録！第{rank}位にランクイン！")
                self.highscore_manager.display_ranking(self.difficulty, num_questions, rank)
            else:
                print("\nハイスコアにはランクインしませんでした。")
                self.highscore_manager.display_ranking(self.difficulty, num_questions)


def show_highscore_menu():
    """ハイスコアメニューを表示します。"""
    manager = HighscoreManager()
    
    while True:
        print("\n=== ハイスコアメニュー ===")
        print("1. ハイスコアを見る")
        print("2. 特定のスコアを削除")
        print("3. ランキングをクリア")
        print("4. 全ランキング概要")
        print("5. 戻る")
        
        choice = input("\n選択してください (1-5): ").strip()
        
        if choice == "1":
            # ハイスコアを見る
            print("\n難易度を選択:")
            print("1. 簡単")
            print("2. 普通")
            print("3. 難しい")
            
            diff_choice = input("選択 (1-3): ").strip()
            if diff_choice == "1":
                difficulty = "easy"
            elif diff_choice == "2":
                difficulty = "medium"
            elif diff_choice == "3":
                difficulty = "hard"
            else:
                print("無効な選択です。")
                continue
            
            print("\n問題数を選択:")
            print("1. 5問")
            print("2. 10問")
            print("3. 20問")
            
            count_choice = input("選択 (1-3): ").strip()
            if count_choice == "1":
                question_count = 5
            elif count_choice == "2":
                question_count = 10
            elif count_choice == "3":
                question_count = 20
            else:
                print("無効な選択です。")
                continue
            
            manager.display_ranking(difficulty, question_count)
            input("\nEnter キーで戻る...")
            
        elif choice == "2":
            # 特定のスコアを削除
            print("\n削除するスコアの難易度を選択:")
            print("1. 簡単")
            print("2. 普通")
            print("3. 難しい")
            
            diff_choice = input("選択 (1-3): ").strip()
            if diff_choice == "1":
                difficulty = "easy"
            elif diff_choice == "2":
                difficulty = "medium"
            elif diff_choice == "3":
                difficulty = "hard"
            else:
                print("無効な選択です。")
                continue
            
            print("\n問題数を選択:")
            print("1. 5問")
            print("2. 10問")
            print("3. 20問")
            
            count_choice = input("選択 (1-3): ").strip()
            if count_choice == "1":
                question_count = 5
            elif count_choice == "2":
                question_count = 10
            elif count_choice == "3":
                question_count = 20
            else:
                print("無効な選択です。")
                continue
            
            manager.display_ranking(difficulty, question_count)
            
            try:
                rank = int(input("\n削除する順位を入力 (1-5、0でキャンセル): ").strip())
                if rank == 0:
                    continue
                if manager.delete_specific_score(difficulty, question_count, rank):
                    print("削除しました。")
                else:
                    print("削除に失敗しました。")
            except ValueError:
                print("無効な入力です。")
            
        elif choice == "3":
            # ランキングをクリア
            print("\n=== ランキングクリア ===")
            print("1. 特定のランキングをクリア")
            print("2. すべてのランキングをクリア")
            print("3. キャンセル")
            
            clear_choice = input("選択 (1-3): ").strip()
            
            if clear_choice == "1":
                print("\nクリアする難易度を選択:")
                print("1. 簡単")
                print("2. 普通")
                print("3. 難しい")
                
                diff_choice = input("選択 (1-3): ").strip()
                if diff_choice == "1":
                    difficulty = "easy"
                elif diff_choice == "2":
                    difficulty = "medium"
                elif diff_choice == "3":
                    difficulty = "hard"
                else:
                    print("無効な選択です。")
                    continue
                
                print("\n問題数を選択:")
                print("1. 5問")
                print("2. 10問")
                print("3. 20問")
                
                count_choice = input("選択 (1-3): ").strip()
                if count_choice == "1":
                    question_count = 5
                elif count_choice == "2":
                    question_count = 10
                elif count_choice == "3":
                    question_count = 20
                else:
                    print("無効な選択です。")
                    continue
                
                confirm = input(f"\n本当にクリアしますか？ (y/n): ").strip().lower()
                if confirm == 'y':
                    manager.clear_ranking(difficulty, question_count)
                    
            elif clear_choice == "2":
                confirm = input("\n本当にすべてのランキングをクリアしますか？ (y/n): ").strip().lower()
                if confirm == 'y':
                    manager.clear_ranking()
                    
        elif choice == "4":
            # 全ランキング概要
            manager.show_all_rankings()
            input("\nEnter キーで戻る...")
            
        elif choice == "5":
            break
        else:
            print("無効な選択です。")


def start_game():
    """ゲームを開始します。"""
    quiz = KomatizanQuiz()
    
    # 難易度を選択します
    print("\n難易度を選択してください:")
    print("1. 簡単（4つの数字、3個の演算子）")
    print("2. 普通（6つの数字、5個の演算子）")
    print("3. 難しい（9つの数字、8個の演算子）")
    
    while True:
        difficulty_choice = input("\n難易度を選択してください (1-3、デフォルト: 1): ").strip() or "1"
        if difficulty_choice == "1":
            quiz.difficulty = "easy"
            break
        elif difficulty_choice == "2":
            quiz.difficulty = "medium"
            break
        elif difficulty_choice == "3":
            quiz.difficulty = "hard"
            break
        else:
            print("1、2、または 3 を入力してください。")
    
    # 問題数を選択します
    print("\n問題数を選択してください:")
    print("1. 5問")
    print("2. 10問")
    print("3. 20問")
    print("4. カスタム")
    
    while True:
        count_choice = input("\n選択してください (1-4、デフォルト: 2): ").strip() or "2"
        if count_choice == "1":
            num_questions = 5
            break
        elif count_choice == "2":
            num_questions = 10
            break
        elif count_choice == "3":
            num_questions = 20
            break
        elif count_choice == "4":
            try:
                num_questions = int(input("問題数を入力してください: "))
                if num_questions <= 0:
                    print("正の数を入力してください。")
                    continue
                # カスタム問題数の場合、ハイスコアは記録されないことを通知します
                if num_questions not in [5, 10, 20]:
                    print(f"\n注意: {num_questions}問はハイスコア対象外です。")
                    input("Enter キーで続行...")
                break
            except ValueError:
                print("正しい数値を入力してください。")
        else:
            print("1、2、3、または 4 を入力してください。")
    
    quiz.run_quiz(num_questions)
    input("\nEnter キーでメニューに戻る...")


def main():
    """メイン関数です。"""
    while True:
        print("\n=== 小町算問題出題プログラム ===")
        print("1. ゲームを始める")
        print("2. ハイスコア")
        print("3. 終了")
        
        choice = input("\n選択してください (1-3): ").strip()
        
        if choice == "1":
            start_game()
        elif choice == "2":
            show_highscore_menu()
        elif choice == "3":
            print("\nありがとうございました！またプレイしてください！")
            break
        else:
            print("1、2、または 3 を入力してください。")


if __name__ == "__main__":
    main()
