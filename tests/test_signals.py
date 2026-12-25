import pytest
from backend.engine.detector import analyze
from backend.engine.signals import split_sentences, cv, burstiness, predictability, formulaic

def test_cv_math():
    assert cv([10, 10, 10]) == 0
    assert cv([5, 15]) == pytest.approx(.5)

def test_offsets_abbreviations_and_code():
    t = "Dr. Rao arrived. ```\nx = 1. y\n``` Then he left 😀."
    s = split_sentences(t)
    assert s[0].text == "Dr. Rao arrived."
    assert all(t[x.start:x.end] == x.text for x in s)
    assert all("x = 1" not in " ".join(x.words) for x in s)

@pytest.mark.parametrize("text", ["", "   ", "Hi", "😀😀", "```code```"])
def test_edges(text):
    r = analyze(text)
    assert 0 <= r["score"] <= 100 and r["warnings"]

def test_uniform_scores_higher_than_varied():
    uniform = split_sentences("The cat sat on the mat. " * 4)
    varied = split_sentences("No. The cat sat on the old woven mat by the door for hours. It left. Why would it stay there all day?")
    assert burstiness("", uniform).score > burstiness("", varied).score

def test_predictability_and_formulaic_signals():
    ai_text = (
        "In today's fast-paced landscape, this robust framework serves as a testament to innovation. "
        "Furthermore, it offers a wide range of tools to bridge the gap and streamline daily workflows. "
        "Moreover, teams can harness these tools to streamline daily workflows and unlock potential."
    )
    human_text = (
        "I missed the 6:15 bus by ten seconds. So I walked through the wet alley behind the bakery, "
        "bought two warm buns, and watched sparrows fight over crumbs while traffic crawled past."
    )
    ai_sents, hu_sents = split_sentences(ai_text), split_sentences(human_text)
    assert predictability("", ai_sents).score > predictability("", hu_sents).score
    assert formulaic("", ai_sents).score > formulaic("", hu_sents).score
    res_ai, res_hu = analyze(ai_text), analyze(human_text)
    assert len(res_ai["signals"]) == 6
    assert res_ai["score"] > res_hu["score"]
