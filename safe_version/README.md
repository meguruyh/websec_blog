# 安全版（防御实现）

## 功能概述

- MVC 结构：`app/controllers`、`app/models`、`app/templates`
- 五大模块：用户、文章、评论、分类、后台管理
- 关键安全能力
  - **SQL 注入防御**：统一使用 PyMySQL 参数化查询
  - **XSS 防御**：`app/utils/security.py` 统一转义，模板仅对实体 `|safe` 回显
  - **CSRF 防御**：`csrf_token()` 注入所有表单，控制器调用 `validate_csrf_token`
  - **口令安全**：`werkzeug.security` 哈希存储 + 对比
  - **会话与权限**：文章/评论/分类/后台操作均做登录与角色判断

## 启动方式

```bash
pip install -r requirements.txt  # 如未安装 Flask/PyMySQL
python safe_version/run.py       # 或 flask --app app --debug run
```

## 漏洞对照

| 漏洞 | 安全版实现 |
| --- | --- |
| SQLi | 全部 SQL 使用 `%s` 占位符，不拼接输入 |
| XSS | 入库前先转义，模板仅渲染安全实体 |
| CSRF | 所有表单强制隐藏字段 + 服务端校验 |

> 对照版本位于 `../vuln_version`，便于复现 SQL 注入、XSS、CSRF 三类攻击并比对修复点。

