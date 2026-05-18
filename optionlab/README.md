# OptionLab

OptionLab 是一个美股期权机会监控与风险预警工具。MVP 聚焦机会发现、风险提醒、策略测算和模拟 AI 风险解释，不自动下单，也不直接给出买入/卖出指令。

## MVP 功能

- Dashboard：Covered Call、Cash Secured Put、财报波动、异动期权、到期/滚仓提醒统计。
- Watchlist：添加、删除自选股，查看行情、IV Rank、财报和机会状态。
- Portfolio：录入持仓，展示总市值、盈亏、仓位占比、可卖 Covered Call 张数和集中度风险。
- Opportunities：Covered Call、Cash Secured Put、Earnings IV、Unusual Options 四类机会扫描。
- Strategy Detail：展示期权合约、收益测算、盈亏平衡、最大收益、最大风险和到期收益图。
- Alert Center：创建、展示、删除模拟预警，并标记已触发提醒。

## 技术栈

- 前端：React、TypeScript、TailwindCSS、lucide-react、recharts。
- 后端：FastAPI、Python 3.11+、SQLAlchemy、Pydantic。
- 数据库：开发默认 SQLite；可通过 `DATABASE_URL` 切换到 MySQL 等 SQLAlchemy 支持的数据源。

## 项目结构

```text
optionlab/
  backend/
    app/
      main.py
      database.py
      models/
      routers/
      schemas/
      services/
      seed_data.py
  frontend/
    src/
      App.tsx
      api/
      components/
      types.ts
  README.md
```

## 后端启动

```bash
cd optionlab/backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python -m app.seed_data
uvicorn app.main:app --reload
```

后端默认运行在 `http://localhost:8000`。

## 前端启动

```bash
cd optionlab/frontend
npm install
npm run dev
```

前端默认运行在 `http://localhost:5173`。如需修改 API 地址，可设置：

```bash
set VITE_API_BASE=http://localhost:8000
```

## 初始化模拟数据

```bash
cd optionlab/backend
python -m app.seed_data
```

种子数据包括：

- IREN、CRCL、GLXY、NVDA、TSLA、SOFI、PLTR、MSTR、QQQ、SPY 等自选股。
- 每个标的 3 个到期日，每个到期日 10 个 Call 和 10 个 Put。
- 预置持仓、融资负债展示、Covered Call 机会、Cash Secured Put 机会。
- 财报 IV 提醒、异动期权、到期/滚仓提醒和已触发预警。

## API 列表

- `GET /api/dashboard/summary`
- `GET /api/watchlist`
- `POST /api/watchlist`
- `DELETE /api/watchlist/{symbol}`
- `GET /api/portfolio`
- `POST /api/portfolio`
- `GET /api/opportunities/covered-calls`
- `GET /api/opportunities/cash-secured-puts`
- `GET /api/opportunities/earnings`
- `GET /api/opportunities/unusual-options`
- `GET /api/options/chain/{symbol}`
- `GET /api/strategy/{strategy_id}`
- `GET /api/alerts`
- `POST /api/alerts`
- `PUT /api/alerts/{alert_id}`
- `DELETE /api/alerts/{alert_id}`

## 后续接入真实数据源

当前行情、期权链、财报和异动期权均来自 `seed_data.py`。后续可以在 `backend/app/services/` 下新增数据源适配器，例如：

- `market_data_provider.py`：负责股票行情、成交量、市值。
- `options_data_provider.py`：负责期权链、Greeks、OI、Volume、IV。
- `earnings_provider.py`：负责财报日期、历史财报波动和预估 EPS。

保持路由和前端契约不变，只替换服务层的数据来源即可。生产环境接入真实数据时，应增加缓存、限流、数据质量校验和异常降级逻辑。

## 风险免责声明

本工具仅用于期权策略分析、风险监控和学习研究，不构成任何投资建议。期权交易具有高风险，可能导致本金损失。用户应根据自身风险承受能力独立决策。
