# -*- coding: utf-8 -*-
"""기록 CSV 를 읽어 분류별로 묶어 보는 프로그램.

실행
    python3 main.py

    python main.py --subject English --export result.csv
"""
import argparse
import csv

import config

# 공부시간 CSV에서 확인한 동일 과목의 대체 표기.
과목_별칭 = {
    "영 어": "영어", "English": "영어",
    "수 학": "수학", "Math": "수학",
    "물 리": "물리", "Programming": "프로그래밍",
}


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    with open(경로, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def 분류명(이름, 설정):
    if 설정["이름"] == "공부시간":
        이름 = 이름.strip()
        return 과목_별칭.get(이름, 이름)
    return 이름


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고 (날짜, 분류, 수치) 목록으로 바꾼다."""
    남김 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 분류명(행[설정["분류열"]], 설정)
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0 or 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림


def 묶기(남김):
    """분류별 합계, 건수, 최댓값을 입력 순서대로 집계한다."""
    결과 = {}
    for _, 분류, 값 in 남김:
        합계, 건수, 최대 = 결과.get(분류, (0, 0, 값))
        결과[분류] = (합계 + 값, 건수 + 1, max(최대, 값))
    return 결과


def 표_찍기(제목, 표, 단위):
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=표.get, reverse=True):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))


def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)
    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")


def 내보내기(경로, 남김, 설정):
    묶음 = 묶기(남김)
    단위 = 설정["단위"]
    with open(경로, "x", encoding="utf-8-sig", newline="") as 파일:
        표 = csv.writer(파일)
        표.writerow([설정["분류열"], f"합계({단위})", "건수", f"최댓값({단위})"])
        for 이름 in sorted(묶음, key=lambda k: 묶음[k][0], reverse=True):
            표.writerow([이름, *묶음[이름]])


def main():
    명령 = argparse.ArgumentParser(description="CSV 기록 분석")
    명령.add_argument("--subject", help="검색할 분류 이름 또는 과목 별칭")
    명령.add_argument("--export", help="새로 저장할 CSV 파일 경로")
    옵션 = 명령.parse_args()
    설정 = config.설정()
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    if 옵션.subject is not None:
        대상 = 분류명(옵션.subject, 설정)
        남김 = [행 for 행 in 남김 if 행[1] == 대상]
        print(f"검색 결과: {대상} ({len(남김)}건)")
        if not 남김:
            print("일치하는 기록이 없습니다.")
            return

    분석하고_출력하기(남김, 설정)
    if 옵션.export:
        try:
            내보내기(옵션.export, 남김, 설정)
        except OSError as 오류:
            명령.error(f"새 파일을 저장할 수 없습니다. {오류}")
        print(f"CSV 저장 완료: {옵션.export}")


if __name__ == "__main__":
    main()
