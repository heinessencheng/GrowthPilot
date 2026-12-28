# GrowthPilot ｜ 电商用户行为分析与精细化运营

[打开交互看板](https://heinessencheng.github.io/GrowthPilot/) · [五页商业分析报告](docs/GrowthPilot.pdf) · [指标口径与数据来源](docs/METRICS.md)

**购物车漏斗能解释多少购买？** 淘宝样本中，首次浏览后 24 小时内有 770 个用户商品组合发生购买，其中仅 40 个出现完整的「浏览 → 加购 → 购买」路径。建议同时追踪浏览购买率和购物车转化率，避免遗漏其他购买路径。

![24 小时转化看板](screenshots/overview.png)

## 从用户行为到运营决策

| 问题 | 分析结果 | 业务建议 |
| --- | --- | --- |
| 完整路径为什么少？ | 728 个购买组合在首次浏览后未见加购，其中 68 个此前加过购。另 2 个先买后加购 | 补充购买入口和购物车状态，不能直接推断为立即购买 |
| 谁适合进入提醒实验？ | 加购未买共 475 个组合，涉及 282 人 | 按人去重，触达前排除已购和退订用户 |
| 能否预测短期未购？ | 逻辑回归在 1,909 个时间外验证组合上 ROC AUC 为 0.652，购买类 AP 为 9.56% | [查看风险分层](screenshots/risk.png)。高风险不能说明发券收益高 |
| 发券能否盈利？ | 默认假设下盈亏平衡购买率约 3.65% | 调整券额和购买率，比较增量利润。此处为模拟，未实际投放 |

## 独立案例 · 邮件营销随机实验

用 Hillstrom 公开实验复盘 64,000 名消费者的两周表现。男装邮件组相对无邮件组的购买率提高约 **0.681 个百分点**，人均消费差约 **0.770 美元**。12 项分群交互检验经 Holm 校正均未达到 5% 显著性水平。现有证据不足以据此缩小受众。

[查看实验结果截图](screenshots/experiment.png) · [统计分析代码](src/experiment.py)

两个案例来自独立样本。邮件实验的结果不能外推为淘宝优惠券效果。

## 代码导览

| 环节 | 实现 |
| --- | --- |
| [SQLite 数据清洗与特征提取](sql/funnel.sql) | 窗口函数定位首次浏览，条件聚合识别后续路径，按首次加购前后 24 小时构造特征和标签 |
| [Python 建模与构建](src/build.py) | NumPy、scikit-learn 训练逻辑回归，按品类和时间窗汇总数据 |
| [实验分析](src/experiment.py) | SciPy 比例与 Welch 检验、Bootstrap 区间、Holm 校正和分群差异 |
| [质量检查](src/audit.py) | Python 逐对扫描验证 SQL 路径，核对标签与模型稳健性 |
| [网页模板](web/app.html) · [实验交互](web/email.js) | 原生 HTML、CSS 和 JavaScript，将汇总数据嵌入单文件看板 |

## 本地复现

只查看看板可直接打开 index.html。复算请在仓库根目录运行以下命令，测试环境为 Python 3.14。

~~~bash
python -m pip install -r requirements.txt
python src/build.py
python src/audit.py
~~~

首次运行会下载并校验两个文件。若网络受限，可从[来源说明](docs/METRICS.md)获取对应版本，分别保存为根目录的 sample.csv 和 hillstrom.csv.gz，后者保留压缩格式。审计脚本会重跑构建并检查 61,765 条路径及 4,591 个弃购标签。PDF 是本次分析快照，不随构建自动更新。

## 数据与边界

- [淘宝 UserBehavior 第三方样本](https://github.com/OrzPiggy/UserBehavior) · 2017 年 11 月 25 日至 12 月 3 日，清洗后 99,874 条行为，结论限于此样本。
- [Kevin Hillstrom · MineThatData](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) · 2008 年零售邮件随机实验，本文为公开数据复盘。

仓库仅包含分析代码、汇总结果与展示材料。原始数据的使用与再分发请遵循各来源的许可条件。
