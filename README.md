# GrowthPilot  ·  电商用户行为分析与精细化运营

[打开交互看板](https://heinessencheng.github.io/GrowthPilot/)

这个作品用两个独立案例回答两个问题。用户在购买前经历了哪些步骤？营销干预能带来多少额外购买？

## 推荐演示路线

1. **转化总览**　切换 1、6、24 小时。24 小时内的 770 个浏览后购买组合中，仅 40 个有完整加购路径。没有观察到加购，不能推断用户点了立即购买。
2. **行为分层 → 运营方案 → 营销测算**　选择加购未买，调整购买率和券额，观察利润与预算变化。所有成本参数均为模拟假设。
3. **弃购预警**　查看按时间留出的验证集。逻辑回归 AUC 为 0.652，风险排序无法说明发券收益。
4. **营销实验**　查看独立邮件实验的总体效果和 12 项分群检验。多重校正后，分群效果差异仍需独立验证。

## 方法与来源

Python、SQLite、scikit-learn 和 SciPy 完成离线分析。网页使用 HTML、CSS 和 JavaScript，直接打开 index.html 即可操作。

- [淘宝行为样本](https://github.com/OrzPiggy/UserBehavior) · 2017 年 11 月 25 日至 12 月 3 日的第三方样本，结论限于该样本。
- [Kevin Hillstrom 的 MineThatData 实验](https://blog.minethatdata.com/2008/03/minethatdata-e-mail-analytics-and-data.html) · 2008 年零售邮件随机实验，观察两周。不可将其效果外推至淘宝发券。

本仓库只展示个人分析与汇总结果，不提供原始记录。
