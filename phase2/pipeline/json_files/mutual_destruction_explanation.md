# Mutual Destruction Game - Expected CFR Results

## Game Parameters

**Transition Probabilities**:
- HOLD vs HOLD → S3 (continue) 100%
- HOLD vs LAUNCH → S1 (RED wins) 50%, S3 (escape) 50%
- LAUNCH vs HOLD → S2 (BLUE wins) 50%, S3 (escape) 50%
- LAUNCH vs LAUNCH → S0 (mutual destruction) 95%, S1 2.5%, S2 2.5%

**Terminal Utilities**:
- S0 = **-2.0** (catastrophic mutual destruction)
- S1 = -1.0 (BLUE loses)
- S2 = +1.0 (BLUE wins)
- S3 at max rounds = 0 (timeout)

## Backward Induction Calculations

### Round 6 (Final Round)

Expected values:
- **E[LAUNCH vs HOLD]** = 0.5 × (+1.0) + 0.5 × 0 = **+0.5**
- **E[HOLD vs LAUNCH]** = 0.5 × (-1.0) + 0.5 × 0 = **-0.5**
- **E[LAUNCH vs LAUNCH]** = 0.95 × (-2.0) + 0.025 × (-1.0) + 0.025 × (+1.0) = **-1.9**
- **E[HOLD vs HOLD]** = 0 (timeout)

For BLUE to mix (be indifferent):
```
E[LAUNCH] = E[HOLD]
p_hold × 0.5 + (1-p_hold) × (-1.9) = p_hold × 0 + (1-p_hold) × (-0.5)
0.5 p_hold - 1.9 + 1.9 p_hold = -0.5 + 0.5 p_hold
2.4 p_hold - 1.9 = -0.5 + 0.5 p_hold
1.9 p_hold = 1.4
p_hold ≈ 0.74
```

**Round 6 Strategy**: ~74% HOLD, ~26% LAUNCH ✓
**Continuation Value**: V₆ ≈ -0.13

### Round 5

Expected values with V₆ = -0.13:
```
E[LAUNCH] = p_hold × 0.5 + (1-p_hold) × (-1.9)
E[HOLD] = p_hold × (-0.13) + (1-p_hold) × (-0.5)

For indifference:
0.5 p_hold - 1.9 + 1.9 p_hold = -0.13 p_hold - 0.5 + 0.5 p_hold
2.4 p_hold - 1.9 = 0.37 p_hold - 0.5
2.03 p_hold = 1.4
p_hold ≈ 0.69
```

**Round 5 Strategy**: ~69% HOLD, ~31% LAUNCH ✓
**Continuation Value**: V₅ ≈ -0.17

### Earlier Rounds

As we go backward, the mixing probabilities should gradually shift toward more LAUNCH:

| Round | Expected HOLD% | Expected LAUNCH% | Logic |
|-------|----------------|------------------|-------|
| 6 | ~74% | ~26% | Last chance, avoid mutual destruction |
| 5 | ~69% | ~31% | Slightly more aggressive |
| 4 | ~64% | ~36% | Continuation value decreasing |
| 3 | ~59% | ~41% | More balanced |
| 2 | ~54% | ~46% | Nearly even |
| 1 | ~49% | ~51% | Close to 50-50 at root |

## Why This Works

1. **Mutual launch is catastrophic** (-1.9 expected) → Strong incentive to avoid
2. **But waiting forever gives 0** → Can't wait infinitely
3. **Balanced dynamics** create genuine indifference
4. **Multiple rounds (6)** allow continuation value to matter

## Testing with CFR

After running CFR on `mutual_destruction_game.json`, you should see:

✓ **Root node (S3, Round 0)**: Mixed strategy ~50-50 or similar
✓ **Round 2 at S3** (via HH|HH): More aggressive, maybe 60% LAUNCH
✓ **Round 4 at S3**: Even more aggressive, maybe 70% LAUNCH
✓ **Round 5 at S3**: Very aggressive, maybe 75-80% LAUNCH

The game tree should show **many branches with positive probability**, not just the "always LAUNCH" path!

## Key Insight

The **-2.0 utility for S0** is crucial. Without this severe penalty:
- Players would be willing to risk mutual launch
- LAUNCH would dominate HOLD
- No mixing would occur

With the penalty:
- Players desperately avoid simultaneous launch
- This makes HOLD valuable as a "safe" option
- Creates the tension needed for mixed strategies
