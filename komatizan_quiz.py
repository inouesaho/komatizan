#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小町算問題出題プログラム

1から9までの数字を1回ずつ使った小町算の問題を生成し、ユーザーの回答を判定するプログラムです。
"""

import random
import time
from typing import Dict, List, Tuple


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
    
    def get_user_operators(self, num_ops: int) -> str:
        """ユーザーから演算子列を取得します。
        
        Parameters:
            num_ops: 必要な演算子の個数です。
            
        Returns:
            str: ユーザーの入力した演算子列です。
        """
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
    
    def display_result(self, is_correct: bool, target: int):
        """結果を表示します。
        
        Parameters:
            is_correct: 正解かどうかです。
            target: 目標値です。
        """
        if is_correct:
            print("正解です！🎉")
            self.score += 1
        else:
            print(f"不正解です。目標値は {target} でした。")
        
        self.total_questions += 1
        print(f"現在のスコア: {self.score}/{self.total_questions}")
        print("-" * 30)
    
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
            user_ops = self.get_user_operators(num_ops)
            end_time = time.time()
            
            is_correct = self.check_answer(user_ops, target, digits)
            self.display_result(is_correct, target)
            
            # 不正解の場合は一例の正解を表示します
            if not is_correct:
                shown = []
                for d, op in zip(digits[:-1], solution_ops):
                    shown.append(str(d))
                    shown.append(op)
                shown.append(str(digits[-1]))
                print(f"一例の正解: {''.join(shown)} = {target}")
            
            # 回答時間を表示します
            elapsed_time = end_time - start_time
            self.total_time += elapsed_time  # 合計時間に加算します
            
            if elapsed_time >= 60:
                minutes = int(elapsed_time // 60)
                seconds = int(elapsed_time % 60)
                print(f"回答時間: {minutes}分{seconds}秒")
            else:
                print(f"回答時間: {elapsed_time:.1f}秒")
        
        self.show_final_result()
    
    def show_final_result(self):
        """最終結果を表示します。"""
        print("\n=== 最終結果 ===")
        print(f"正解数: {self.score}/{self.total_questions}")
        
        if self.total_questions > 0:
            accuracy = (self.score / self.total_questions) * 100
            print(f"正答率: {accuracy:.1f}%")
            
            # 平均回答時間を計算して表示します
            average_time = self.total_time / self.total_questions
            if average_time >= 60:
                minutes = int(average_time // 60)
                seconds = int(average_time % 60)
                print(f"平均回答時間: {minutes}分{seconds}秒")
            else:
                print(f"平均回答時間: {average_time:.1f}秒")
        
        if self.score == self.total_questions:
            print("全問正解です！素晴らしいです！🏆")
        elif self.score >= self.total_questions * 0.8:
            print("優秀な成績です！👏")
        elif self.score >= self.total_questions * 0.6:
            print("よく頑張りました！👍")
        else:
            print("もう一度挑戦してみましょう！💪")


def main():
    """メイン関数です。"""
    quiz = KomatizanQuiz()
    
    # 難易度を選択します
    print("=== 小町算問題出題プログラム ===")
    print("\n難易度を選択してください:")
    print("1. 簡単（4つの数字、3個の演算子）")
    print("2. 普通（6つの数字、5個の演算子）")
    print("3. 難しい（9つの数字、8個の演算子）")
    
    while True:
        try:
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
        except ValueError:
            print("正しい数値を入力してください。")
    
    try:
        num_questions = int(input("\n問題数を入力してください (デフォルト: 10): ") or "10")
        if num_questions <= 0:
            print("正の数を入力してください。デフォルトの 10 問で開始します。")
            num_questions = 10
    except ValueError:
        print("正しい数値を入力してください。デフォルトの 10 問で開始します。")
        num_questions = 10
    
    quiz.run_quiz(num_questions)


if __name__ == "__main__":
    main()
