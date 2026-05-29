# medinsure-nl-query-gateway

医保数据自然语言查询网关：医院信息科/医保办通过自然语言查询医保结算数据，AI 生成 SQL，输出结构化报表与异常清单，同时锁定 L1 只读权限、记录完整审计日志。

## 功能特性

- **自然语言查询**：NL → SQL 转换，支持医保结算数据查询
- **巡检模式**：统计异常 + ICD 编码分布异常检测
- **数据血缘追溯**：从 HIS → 费用系统 → 医保上传的字段级血缘链
- **合规报告生成**：供飞行检查举证的 JSON/HTML 报告
- **L1/L2 权限分级**：查询只读权限、巡检只读标注权限
- **完整审计日志**：JSONL 格式，按天轮转

## 目标岗位

- 信息科（primary）
- 医保办（secondary）
- 医务部（合规举证）

## 触发场景

- 信息科响应医保局临时数据提取
- 月度结算异常巡检
- 飞行检查数据溯源

## 技术栈

- Python 3.11 + FastAPI + Typer
- SQLGlot（SQL 解析验证）
- OpenAI Compatible API（NL → SQL）
- pandas（数据处理）

## 安装

```bash
# 克隆后安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env，填入 OPENAI_API_KEY
```

## 配置

编辑 `config.yaml` 修改：

- `nl.confidence_threshold`：置信度阈值（默认 0.85）
- `audit.log_dir`：审计日志目录（默认 logs/）
- `anomaly.zscore_threshold`：z-score 异常阈值（默认 3.0）
- `schema.field_aliases`：字段别名字典

## 使用

### CLI 模式

```bash
# 查询模式
python -m src.cli.commands query --nl "最近一周内科门急诊结算TOP10科室" --output json

# 巡检模式
python -m src.cli.commands inspect --start-date 2026-01-01 --end-date 2026-01-31 --output html
```

### API 模式

```bash
# 启动服务
uvicorn src.main:app --host 0.0.0.0 --port 8000

# 健康检查
curl http://localhost:8000/health

# 查询接口
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"nl_query": "最近一个月骨科手术结算"}'

# 巡检接口
curl "http://localhost:8000/inspect?start_date=2026-01-01&end_date=2026-01-31"

# 审计日志查询
curl "http://localhost:8000/audit?start_date=2026-05-01"

# 数据血缘追溯
curl "http://localhost:8000/lineage/<billing_id>"

# 合规报告
curl "http://localhost:8000/report/compliance?billing_id=<sample>&format=html"
```

## API 文档

访问 http://localhost:8000/docs 查看交互式 API 文档。

## 部署

### Docker 部署

```bash
docker-compose up -d
```

### 环境变量配置

复制 `.env.example` 为 `.env`，填入 `OPENAI_API_KEY` 等配置。

### 验证

```bash
curl http://localhost:8000/health
curl -X POST http://localhost:8000/query \
  -H 'Content-Type: application/json' \
  -d '{"nl_query":"最近一周内科结算"}'
```

停止服务：

```bash
docker-compose down
```

## 测试

```bash
pytest tests/ -v
```

## 项目结构

```
medinsure-nl-query-gateway/
├── src/
│   ├── nl/          # 自然语言解析与 SQL 生成
│   ├── data/        # 数据接入适配层
│   ├── engine/      # 异常检测引擎
│   ├── audit/       # 审计日志与报告生成
│   ├── api/         # FastAPI 路由
│   ├── cli/         # Typer CLI 入口
│   ├── main.py      # FastAPI 主入口
│   └── config.py    # 配置加载
├── tests/           # 单元测试
├── data/sample/     # 脱敏样例数据
├── config.yaml     # 配置文件
├── requirements.txt # 依赖清单
├── Dockerfile
└── docker-compose.yml
```

## 许可证

MIT License

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |