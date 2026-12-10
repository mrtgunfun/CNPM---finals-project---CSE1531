"""CompatibilityChecker: 05 quy tắc kiểm tra tương thích Build PC (báo cáo mục 3.4.4).

Hàm check() nhận danh sách (Product, số lượng) và trả về danh sách kết quả
{rule, level, message}. level = "error" chặn thêm vào giỏ, "warning" vẫn cho phép.
"""
import re

PSU_LOAD_LIMIT = 0.8  # BR-R4: tổng TDP không vượt 80% công suất danh định

FORM_ALIASES = {"matx": "microatx", "microatx": "microatx", "atx": "atx", "eatx": "eatx", "miniitx": "miniitx", "itx": "miniitx"}


def _norm_form(value):
    key = re.sub(r"[^a-z0-9]", "", str(value or "").lower())
    return FORM_ALIASES.get(key, key)


def _first(parts, ctype):
    return next((p for p, _ in parts if p.component_type == ctype), None)


def _result(rule, level, message):
    return {"rule": rule, "level": level, "message": message}


def check(parts):
    """parts: list[(Product, qty)]"""
    results = []
    cpu, board, ram = _first(parts, "CPU"), _first(parts, "Mainboard"), _first(parts, "RAM")
    psu, case = _first(parts, "PSU"), _first(parts, "Case")

    # BR-R1: Socket CPU = Socket Mainboard
    if cpu and board:
        if cpu.socket and board.socket:
            if cpu.socket.strip().lower() != board.socket.strip().lower():
                results.append(_result("BR-R1", "error", f"CPU ({cpu.socket}) không tương thích Mainboard ({board.socket})."))
        else:
            results.append(_result("BR-R1", "warning", "Thiếu dữ liệu Socket của CPU hoặc Mainboard nên chưa kiểm tra được."))

    # BR-R2: chuẩn RAM
    if ram and board:
        if ram.ram_type and board.ram_type:
            if ram.ram_type.strip().upper() != board.ram_type.strip().upper():
                results.append(_result("BR-R2", "error", f"RAM {ram.ram_type} không lắp được trên Mainboard {board.ram_type}."))
        else:
            results.append(_result("BR-R2", "warning", "Thiếu dữ liệu chuẩn RAM của RAM hoặc Mainboard nên chưa kiểm tra được."))

    # BR-R3: Bus RAM không vượt Bus tối đa Mainboard (nếu Mainboard không khai báo thì dùng của CPU)
    if ram and ram.bus_speed:
        limit = (board.max_bus if board and board.max_bus else None) or (cpu.max_bus if cpu and cpu.max_bus else None)
        if limit and ram.bus_speed > limit:
            results.append(_result("BR-R3", "warning", f"RAM {ram.bus_speed} MHz sẽ chạy hạ xuống {limit} MHz do giới hạn của Mainboard."))

    # BR-R4: công suất nguồn
    if psu:
        if psu.psu_wattage:
            total_tdp = sum((p.tdp or 0) * q for p, q in parts if p.component_type in ("CPU", "VGA"))
            missing = [p.name for p, _ in parts if p.component_type in ("CPU", "VGA") and not p.tdp]
            limit = int(psu.psu_wattage * PSU_LOAD_LIMIT)
            if total_tdp > limit:
                results.append(_result("BR-R4", "error", f"Tổng TDP {total_tdp} W vượt 80% công suất nguồn {psu.psu_wattage} W ({limit} W)."))
            if missing:
                results.append(_result("BR-R4", "warning", f"Chưa có TDP của: {', '.join(missing)}; tổng công suất có thể thấp hơn thực tế."))
        else:
            results.append(_result("BR-R4", "warning", "Thiếu dữ liệu công suất của nguồn nên chưa kiểm tra được."))

    # BR-R5: Form Factor Mainboard nằm trong danh sách Case hỗ trợ
    if board and case:
        if board.form_factor and case.supported_form_factors:
            supported = {_norm_form(x) for x in re.split(r"[,;/|]", case.supported_form_factors) if x.strip()}
            if _norm_form(board.form_factor) not in supported:
                results.append(_result("BR-R5", "error", f"Mainboard {board.form_factor} không lắp vừa Case chỉ hỗ trợ {case.supported_form_factors}."))
        else:
            results.append(_result("BR-R5", "warning", "Thiếu dữ liệu Form Factor của Mainboard hoặc Case nên chưa kiểm tra được."))

    return results


def summarize(parts):
    results = check(parts)
    errors = [r for r in results if r["level"] == "error"]
    warnings = [r for r in results if r["level"] == "warning"]
    return {
        "valid": not errors,
        "canAddToCart": not errors,
        "errors": errors,
        "warnings": warnings,
        "results": results,
        "totalTdp": sum((p.tdp or 0) * q for p, q in parts if p.component_type in ("CPU", "VGA")),
    }
