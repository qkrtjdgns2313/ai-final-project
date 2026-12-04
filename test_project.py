import pytest

from config import DOMAINS
from main import 묶기, 읽기, 정제


설정 = DOMAINS["공부시간"]


def 행(시간, 과목="수학"):
    return {"날짜": "2026-03-02", "과목": 과목, "시간": 시간}


def test_정상_행은_날짜와_과목과_분을_유지한다():
    남김, 버림 = 정제([행("45")], 설정)
    assert 남김 == [("2026-03-02", "수학", 45)]
    assert sum(버림.values()) == 0


def test_빈_시간과_문자는_각각의_사유로_버린다():
    남김, 버림 = 정제([행(" "), 행("삼십")], 설정)
    assert 남김 == []
    assert 버림 == {"수치가 비어 있음": 1, "숫자가 아님": 1, "범위 밖": 0}


@pytest.mark.parametrize("분", [-1, 0, 599, 600, 601])
def test_공부시간은_0분과_600분을_포함한다(분):
    남김, 버림 = 정제([행(str(분))], 설정)
    if 0 <= 분 <= 600:
        assert 남김 == [("2026-03-02", "수학", 분)]
        assert 버림["범위 밖"] == 0
    else:
        assert 남김 == []
        assert 버림["범위 밖"] == 1


def test_공백과_영문_별칭은_같은_과목으로_모인다():
    남김, 버림 = 정제([행("60", "수학 "), 행("30", "수 학"), 행("30", " Math ")], 설정)
    assert 묶기(남김) == {"수학": (120, 3, 60)}
    assert [(과목, 분) for _, 과목, 분 in 남김] == [("수학", 60), ("수학", 30), ("수학", 30)]
    assert sum(버림.values()) == 0


def test_없는_CSV는_읽기_오류를_전달한다(tmp_path):
    with pytest.raises(FileNotFoundError):
        읽기(tmp_path / "없는파일.csv")
