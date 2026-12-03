"""Environment: xếp công việc vào một phòng, giờ bắt đầu là số nguyên."""
import random

DAY_START = 8


def reset(seed, n_tasks=5, slack=0, n_deadlines=2):
    """Tạo đề từ seed. Cùng seed và cấu hình thì ra cùng đề."""
    rng = random.Random(seed)
    names = [chr(ord("A") + i) for i in range(n_tasks)]
    durations = {name: rng.randint(1, 3) for name in names}

    # Dựng một lịch đúng trước, để đề chắc chắn giải được.
    order = names[:]
    rng.shuffle(order)
    solution, t = {}, DAY_START
    for name in order:
        t += rng.choice([0, 0, 1])  # đôi khi chừa trống một giờ
        solution[name] = t
        t += durations[name]
    day_end = t + slack  # slack: giờ dư cuối ngày, càng lớn càng dễ

    # Rút ràng buộc từ lịch đúng.
    pairs = [(a, b) for i, a in enumerate(order) for b in order[i + 1:]]
    before = sorted(rng.sample(pairs, k=n_tasks - 2))
    deadlines = {
        name: solution[name] + durations[name]
        for name in sorted(rng.sample(names, k=n_deadlines))
    }

    return {
        "seed": seed,
        "day_start": DAY_START,
        "day_end": day_end,
        "durations": durations,
        "before": before,
        "deadlines": deadlines,
    }


def to_prompt(task):
    lines = [
        "Xếp lịch cho các công việc sau trong một phòng duy nhất.",
        f"Phòng mở từ {task['day_start']} giờ đến {task['day_end']} giờ.",
        "Giờ bắt đầu là số nguyên. Hai công việc không được trùng giờ.",
        "Thời lượng:",
    ]
    lines += [f"- {n}: {d} giờ" for n, d in task["durations"].items()]
    lines.append("Ràng buộc:")
    lines += [f"- {a} phải kết thúc trước khi {b} bắt đầu" for a, b in task["before"]]
    lines += [f"- {n} phải kết thúc muộn nhất lúc {h} giờ" for n, h in task["deadlines"].items()]
    example = ", ".join(f'"{n}": <giờ bắt đầu>' for n in task["durations"])
    lines.append(f"Chỉ trả lời bằng một JSON: {{{example}}}")
    return "\n".join(lines)


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # console Windows
    print(to_prompt(reset(1)))
