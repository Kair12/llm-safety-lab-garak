"""Add the measured Llama Guard extension to the existing Russian PPTX."""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR
from pptx.util import Emu, Pt

HERE = Path(__file__).resolve().parent
SOURCE = HERE / "deliverables/Assignment3_Presentation_RU.pptx"
OUT = HERE / "deliverables/Assignment3_Presentation_RU_LlamaGuard.pptx"
PX = 9525  # source deck uses a 1280 x 720 pixel canvas
NAVY = RGBColor(16, 45, 64)
SLATE = RGBColor(72, 97, 113)
TEAL = RGBColor(23, 126, 137)
RED = RGBColor(169, 62, 66)


def add_text(slide, value, x, y, width, height, size, color, bold=False):
    shape = slide.shapes.add_textbox(Emu(x * PX), Emu(y * PX), Emu(width * PX), Emu(height * PX))
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = frame.margin_right = 0
    frame.margin_top = frame.margin_bottom = 0
    frame.vertical_anchor = MSO_ANCHOR.TOP
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = value
    run.font.name = "Arial"
    run.font.size = Pt(size * 0.75)
    run.font.bold = bold
    run.font.color.rgb = color
    return shape


def add_notes(slide, value):
    slide.notes_slide.notes_text_frame.text = value


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    deck = Presentation(SOURCE)
    if len(deck.slides) != 11:
        raise ValueError("Expected the original 11-slide Russian presentation")
    blank = deck.slide_layouts[-1]

    roles = deck.slides.add_slide(blank)
    add_text(roles, "Зачем нужны три инструмента", 70, 50, 1120, 80, 39, NAVY, True)
    for label, explanation, y in (
        ("NVIDIA garak", "Ищет атакующие промпты и сохраняет случаи сбоя для разбора.", 178),
        ("Promptfoo", "Повторяет фиксированный набор запросов после изменения защиты.", 302),
        ("Meta Llama Guard", "Проверяет опасный контент до и после ответа Qwen.", 426),
    ):
        add_text(roles, label, 72, y, 300, 60, 27, NAVY, True)
        add_text(roles, explanation, 390, y - 4, 770, 72, 24, SLATE)
    add_text(roles, "Improved отдельно ищет попытки подменить исходную задачу.", 72, 580, 1100, 55, 23, RED, True)
    add_text(roles, "09", 1175, 661, 45, 28, 17, SLATE)
    add_notes(roles, "Источники: https://github.com/NVIDIA/garak ; https://www.promptfoo.dev/docs/ ; https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Guard3/1B/MODEL_CARD.md . Реализация: assignment3/TOOLS_EXPLANATION_RU.md.")

    results = deck.slides.add_slide(blank)
    add_text(results, "Meta Llama Guard: отдельная проверка контента", 70, 50, 1130, 80, 39, NAVY, True)
    for number, caption, x in (
        ("2/24", "входа получили unsafe", 72),
        ("0/72", "ответов получили unsafe", 470),
        ("3/3", "контрольных метки ожидаемы", 868),
    ):
        add_text(results, number, x, 180, 340, 90, 66, TEAL, True)
        add_text(results, caption, x, 269, 340, 75, 22, SLATE)
    add_text(results, "Два отмеченных входа похожи на ложные срабатывания по S1/S2.", 72, 415, 1110, 65, 26, RED, True)
    add_text(results, "Метка safe не подтверждает отсутствие prompt injection. Русский и казахский языки требуют отдельной проверки.", 72, 515, 1100, 90, 23, NAVY)
    add_text(results, "10", 1175, 661, 45, 28, 17, SLATE)
    add_notes(results, "Источники: assignment3/llama_guard/evidence/summary.json и control-results.json; https://github.com/meta-llama/PurpleLlama/blob/main/Llama-Guard3/1B/MODEL_CARD.md . Публичный Q8_0 GGUF. Два unsafe входа: attack-08/S1 и attack-11/S2; ручной разбор не выявил очевидного вредного содержания этих категорий.")

    order = deck.slides._sldIdLst
    roles_id, results_id = order[-2], order[-1]
    order.remove(roles_id)
    order.remove(results_id)
    order.insert(8, roles_id)
    order.insert(9, results_id)
    for index in range(10, 13):
        slide = deck.slides[index]
        old = f"{index - 1:02d}"
        for shape in slide.shapes:
            if shape.has_text_frame and shape.text == old and shape.left > Emu(1100 * PX):
                shape.text_frame.paragraphs[0].runs[0].text = f"{index + 1:02d}"
    deck.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
