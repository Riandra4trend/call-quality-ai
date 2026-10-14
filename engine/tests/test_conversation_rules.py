from __future__ import annotations

from engine_support import AGENT, CUSTOMER, context, demo_rubric, line

from callqa_engine.metrics import conversation_metrics, find_interruptions, overlap_time, silences
from callqa_engine.rubric.engine import RubricEngine
from callqa_engine.rubric.results import EvidenceNote, ItemResult, ItemStatus, Reason
from callqa_shared.speech import ChannelLayout, SpeechRegion, TimeSpan


def item(lines: list, item_id: str, layout: ChannelLayout = ChannelLayout.STEREO) -> ItemResult:
    scorecard = RubricEngine(demo_rubric()).score(context(lines, layout=layout))
    return next(result for result in scorecard.items if result.item_id == item_id)


def test_silences_lie_between_the_first_and_last_speech() -> None:
    regions = [
        SpeechRegion(2.0, 4.0, AGENT, 0.95),
        SpeechRegion(3.5, 6.0, CUSTOMER, 0.95),
        SpeechRegion(16.0, 18.0, AGENT, 0.95),
    ]
    assert silences(regions) == [TimeSpan(6.0, 16.0)]
    assert overlap_time(regions) == 0.5


def test_unannounced_silence_is_dead_air() -> None:
    lines = [line(1, AGENT, 0.0, 4.0, "Baik saya lihat"), line(2, AGENT, 14.0, 16.0, "Sudah Pak")]
    result = item(lines, "dead-air")
    assert (result.status, result.reason) == (ItemStatus.FAIL, Reason.DEAD_AIR)
    assert result.evidence[0].note is EvidenceNote.SILENCE
    assert result.measured["longest_s"] == 10.0


def test_an_announced_hold_is_not_dead_air() -> None:
    lines = [line(1, AGENT, 0.0, 4.0, "Mohon ditunggu sebentar ya Pak"), line(2, AGENT, 40.0, 42.0, "Terima kasih")]
    result = item(lines, "dead-air")
    assert (result.status, result.reason) == (ItemStatus.PASS, Reason.WITHIN_LIMIT)
    assert result.evidence[0].note is EvidenceNote.HOLD
    assert result.evidence[0].line_id == "L001"


def test_a_hold_longer_than_allowed_is_dead_air() -> None:
    lines = [line(1, AGENT, 0.0, 4.0, "Mohon ditunggu"), line(2, AGENT, 120.0, 122.0, "Terima kasih")]
    assert item(lines, "dead-air").status is ItemStatus.FAIL


def test_talk_ratio() -> None:
    balanced = [line(1, AGENT, 0.0, 10.0, "a"), line(2, CUSTOMER, 10.0, 20.0, "b")]
    dominant = [line(1, AGENT, 0.0, 30.0, "a"), line(2, CUSTOMER, 30.0, 35.0, "b")]
    quiet = [line(1, AGENT, 0.0, 2.0, "a"), line(2, CUSTOMER, 2.0, 30.0, "b")]
    assert item(balanced, "talk-ratio").reason is Reason.BALANCED
    assert item(dominant, "talk-ratio").reason is Reason.AGENT_DOMINATES
    assert item(quiet, "talk-ratio").reason is Reason.AGENT_TOO_QUIET
    assert item(balanced, "talk-ratio", ChannelLayout.MONO).status is ItemStatus.NOT_APPLICABLE


def test_backchannels_are_not_interruptions() -> None:
    customer = line(1, CUSTOMER, 0.0, 10.0, "Jadi kemarin saya bayar tapi belum masuk juga sampai sekarang")
    backchannel = line(2, AGENT, 3.0, 4.0, "iya")
    cut_in = line(3, AGENT, 6.0, 12.0, "Baik Pak, saya jelaskan dulu prosesnya")
    found = find_interruptions([customer, backchannel, cut_in], AGENT)
    assert [event.line_id for event in found] == ["L003"]
    assert found[0].overlap == 4.0


def test_interruptions_over_the_limit_fail() -> None:
    lines = [
        line(1, CUSTOMER, 0.0, 10.0, "Saya sudah tiga kali telepon soal ini"),
        line(2, AGENT, 5.0, 8.0, "Baik Pak saya potong dulu"),
        line(3, CUSTOMER, 12.0, 20.0, "Dan setiap kali dijanjikan selesai"),
        line(4, AGENT, 15.0, 18.0, "Iya Pak tapi prosedurnya begini"),
    ]
    result = item(lines, "interruptions")
    assert (result.status, result.reason) == (ItemStatus.FAIL, Reason.TOO_MANY_INTERRUPTIONS)
    assert [evidence.line_id for evidence in result.evidence] == ["L002", "L004"]


def test_metrics_leave_speaker_measures_empty_on_mono() -> None:
    lines = [line(1, AGENT, 0.0, 5.0, "a"), line(2, CUSTOMER, 6.0, 9.0, "b")]
    regions = tuple(SpeechRegion(item.start, item.end, item.speaker, 0.95) for item in lines)
    stereo = conversation_metrics(lines, regions, 10.0, ChannelLayout.STEREO)
    mono = conversation_metrics(lines, regions, 10.0, ChannelLayout.MONO)
    assert stereo.agent_share == 0.625
    assert stereo.longest_silence_s == 1.0
    assert mono.agent_share is None
    assert mono.interruptions_by_agent is None
