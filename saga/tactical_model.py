"""Reference evaluator for the quantized melee-exchange network."""
from tactical_weights import B1, B2, W1, W2


def evaluate(features):
    if len(features) != 10 or any(not isinstance(v, int) or not 0 <= v <= 15 for v in features):
        raise ValueError('expected ten integer features in the range 0..15')
    total = B2
    for weights, bias, output_weight in zip(W1, B1, W2):
        hidden = max(0, min(32767, bias + sum(x * w for x, w in zip(features, weights))))
        total += hidden * output_weight
    return max(-16, min(16, total >> 11))
