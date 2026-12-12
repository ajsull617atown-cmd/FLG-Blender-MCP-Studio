---
title: RAM Management
description: How FLG OS fits 6 models in 12GB
---

# RAM Management

## ZRAM + Swap
```bash
swapon /data/swapfile # 8GB swap on Note 20 Ultra UFS
```

## Strategy
- Keep phi + tinyllama always resident (small)
- Load codellama/mistral on demand via Ollama Team
- LLaVA only when screenshot detected (like your Downloads image)

## OOM Killer
FLG OS custom OOM:
1. Kill llava first
2. Kill codellama second
3. Keep thermal + vault always

Config: `~/.flg/ram.conf`

Related: `docs/ai/fan-thermal-ai.md`
