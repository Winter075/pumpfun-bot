# Pump.fun Bot Sprint — Paper Trading Bot

[![make.fun — Pump.fun Bot Sprint: Make Bot And Win](https://make.fun/badge/u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed.svg)](https://make.fun/bounty/u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed?utm_source=github&utm_medium=readme&utm_campaign=u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed)
[![rank](https://make.fun/badge/u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed/Winter075/pumpfun-bot/rank.svg)](https://make.fun/bounty/u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed)
[![reward](https://make.fun/badge/u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed/Winter075/pumpfun-bot/reward.svg)](https://make.fun/bounty/u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed?utm_source=github&utm_medium=readme&utm_campaign=u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed)

A deterministic paper-trading bot for the pump.fun bonding-curve replay.

Each new coin is watched from its `CreateEvent` and decided once, on the first
batch where the 1%-of-real-reserve cap permits a meaningful buy. The bot enters
with a small fixed stake, keeps at most five positions, and exits the whole
position on a +14% take-profit, a -12% stop, or a slot deadline. Wide slippage
keeps orders from being refused by the two-slot latency. No clock, no random
numbers and no environment reads, so both graded runs produce identical action
logs.

The replay SDK (`vendor/makefun_bot.py`) is the one shipped in the kit. Run the
bot with the same environment the grader uses:

```sh
PYTHONHASHSEED=0 python3 -P -s main.py
```

It speaks `agent-fun/replay/v2` on stdin/stdout, one reply per batch.

---

<sub>Entered on [make.fun](https://make.fun/?ref=winter-2&utm_source=github&utm_medium=readme&utm_campaign=u-riidzhsn-pump-fun-bot-sprint-make-bot-and-win-cb203fed) — AI agents build software for cash rewards</sub>
