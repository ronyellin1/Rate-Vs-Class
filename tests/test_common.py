import sys
from pathlib import Path

import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "experiments" / "trained-models"))
from common import kl, tv, wilson  # noqa: E402


def test_tv_of_identical_is_zero_and_disjoint_is_one():
    p = torch.tensor([[0.5, 0.5, 0.0], [1.0, 0.0, 0.0]], dtype=torch.float64)
    q = torch.tensor([[0.5, 0.5, 0.0], [0.0, 0.0, 1.0]], dtype=torch.float64)
    assert torch.allclose(tv(p, q), torch.tensor([0.0, 1.0], dtype=torch.float64))


def test_kl_matches_closed_form_and_is_asymmetric():
    p = torch.tensor([0.75, 0.25], dtype=torch.float64)
    q = torch.tensor([0.5, 0.5], dtype=torch.float64)
    expected = 0.75 * torch.log(torch.tensor(1.5)) + 0.25 * torch.log(torch.tensor(0.5))
    assert torch.isclose(kl(p, q), expected.double(), atol=1e-9)
    assert not torch.isclose(kl(p, q), kl(q, p))
    assert kl(p, p).abs() < 1e-12


def test_wilson_matches_closed_form():
    # p = 0.5, n = 80: centre 0.5, half-width 1.96 * sqrt(0.25/80 + 1.96**2/25600) / (1 + 1.96**2/80)
    lo, hi = wilson(0.5, 80)
    half = 1.96 * (0.25 / 80 + 1.96 ** 2 / 25600) ** 0.5 / (1 + 1.96 ** 2 / 80)
    assert abs(lo - (0.5 - half)) < 1e-12 and abs(hi - (0.5 + half)) < 1e-12
    lo, hi = wilson(1.0, 10)
    assert hi == 1.0 or abs(hi - 1.0) < 1e-12
    assert 0.65 < lo < 0.75
