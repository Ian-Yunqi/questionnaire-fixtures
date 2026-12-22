"""Generate synthetic responses for offline questionnaire testing."""

import argparse
import itertools
import json
import random
from pathlib import Path


DISCIPLINES = (
    "文学、历史学、哲学等人文类",
    "法学、教育学等社会科学类",
    "经济学、管理学类",
    "理学、工学类",
    "农学、医学类",
    "艺术学、体育类",
    "交叉学科或其他",
)
WRITING_TASKS = (
    "课程论文、读书报告或课程研究报告",
    "学年论文",
    "毕业论文（设计）",
    "学科竞赛、创新创业项目中的研究报告",
    "拟投稿或已经投稿的学术论文",
)
AI_USE = ("是", "否", "不确定某些操作是否属于本问卷所说的AI辅助")
WRITING_TASK_CHOICES = [
    subset
    for size in range(1, len(WRITING_TASKS) + 1)
    for subset in itertools.combinations(WRITING_TASKS, size)
] + [("过去一学年未完成过上述任务",)]


def multiple_choice(rng, valid, exclusive=None):
    if exclusive is not None and rng.randrange(len(valid) + 1) == 0:
        return [exclusive]
    return sorted(rng.sample(valid, rng.randint(1, min(3, len(valid)))))


def ratings(rng, length):
    return [rng.randint(1, 5) for _ in range(length)]


def generate(count, seed=None):
    pool = list(itertools.product(DISCIPLINES, WRITING_TASK_CHOICES, AI_USE))
    if not 1 <= count <= len(pool):
        raise ValueError(f"份数须为 1 到 {len(pool)}")
    rng = random.Random(seed)
    responses = []
    for index, (discipline, tasks, ai_use) in enumerate(rng.sample(pool, count), 1):
        answers = {"1": "本科生", "2": discipline, "3": list(tasks), "4": ai_use}
        if ai_use == "是":
            answers.update({
                "5": rng.randint(1, 4),
                "6": rng.randint(1, 5),
                "7": ratings(rng, 3),
                "8": ratings(rng, 6),
                "9": multiple_choice(rng, (1, 2, 3, 4, 5, 6, 7, 9), exclusive=8),
                "10": ratings(rng, 4),
                "11": multiple_choice(rng, range(1, 11), exclusive=11),
            })
        else:
            answers["12"] = multiple_choice(rng, range(1, 11))

        answers.update({
            "13": ratings(rng, 12),
            "14": ratings(rng, 8),
            "15": rng.randint(1, 4),
            "16": rng.randint(1, 6),
            "17": multiple_choice(rng, range(1, 9), exclusive=9),
            "18": rng.randint(1, 5),
            "19": rng.randint(1, 6),
            "20": "无",
        })
        responses.append({"sample_id": f"synthetic-{index:04d}", "answers": answers})
    return responses


def main():
    parser = argparse.ArgumentParser(description="在本机生成合成问卷样本")
    parser.add_argument("--count", type=int, default=260)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--output", type=Path, default=Path("synthetic_responses.json"))
    args = parser.parse_args()
    try:
        responses = generate(args.count, args.seed)
        with args.output.open("x", encoding="utf-8") as target:
            json.dump({"synthetic": True, "responses": responses}, target, ensure_ascii=False, indent=2)
            target.write("\n")
    except (ValueError, OSError) as exc:
        parser.exit(2, f"{exc}\n")
    print(f"已生成 {len(responses)} 份合成样本：{args.output}")


if __name__ == "__main__":
    main()
