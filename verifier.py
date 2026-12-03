"""Verifier: đọc câu trả lời của model, trả (PASS?, lý do)."""
import json
import re


def _no_duplicate_keys(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("lặp tên công việc")
    return dict(pairs)


def verify(task, answer):
    # 1. Định dạng: cả câu trả lời là một JSON (chỉ cho phép ``` bao ngoài).
    #    Chữ thừa bị loại, nếu không model có thể "đúng rồi tự sửa" mà vẫn PASS.
    text = answer.strip()
    fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if fenced:
        text = fenced.group(1)
    try:
        plan = json.loads(text, object_pairs_hook=_no_duplicate_keys)
    except (ValueError, RecursionError) as e:
        return False, f"không phải một JSON hợp lệ: {e}"
    if not isinstance(plan, dict):
        return False, "JSON không phải một object"

    # 2. Đủ và đúng công việc, giờ là số nguyên.
    durations = task["durations"]
    if set(plan) != set(durations):
        return False, f"sai danh sách công việc: {sorted(plan)}"
    for name, start in plan.items():
        if type(start) is not int:  # loại cả "9", 9.5, true
            return False, f"giờ của {name} không phải số nguyên: {start!r}"

    end = {n: plan[n] + durations[n] for n in plan}

    # 3. Trong giờ mở cửa.
    for n in sorted(plan):
        if plan[n] < task["day_start"] or end[n] > task["day_end"]:
            return False, f"{n} ngoài giờ mở cửa ({plan[n]}-{end[n]})"

    # 4. Không trùng giờ.
    ordered = sorted(plan, key=plan.get)
    for a, b in zip(ordered, ordered[1:]):
        if end[a] > plan[b]:
            return False, f"{a} và {b} trùng giờ"

    # 5. Thứ tự trước sau.
    for a, b in task["before"]:
        if end[a] > plan[b]:
            return False, f"{a} chưa xong trước khi {b} bắt đầu"

    # 6. Hạn chót.
    for n, deadline in task["deadlines"].items():
        if end[n] > deadline:
            return False, f"{n} trễ hạn {deadline} giờ"

    return True, "đạt mọi ràng buộc"
