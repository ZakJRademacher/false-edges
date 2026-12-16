"""The demo's claims, on fewer draws than the demo itself uses."""
from examples import demo


def test_the_harness_tells_a_dice_roll_from_a_real_head_start(capsys):
    got = demo.main(rules=200, draws=300)
    assert got["dice cleared"] == 0 and got["head start"] == "cleared the bar"
    assert abs(got["dice free"]) < 1.7 and -5 < got["dice paid"] < -1.5                     # about 3.2 points a year of costs, and no edge
    assert (got["T000"], got["T001"], got["T002"]) == (1, 1, 2)
    assert 0 <= got["false alarms"] < 0.08 and 0.6 < got["found"] < 0.95
    assert "fake prices removed" in capsys.readouterr().out
    assert got["needed tries"] > got["needed 1"]                                             # the bar rises with every try
