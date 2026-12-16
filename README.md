# Django Blog / Protected Blog

Django 小项目三：一个公开可读、登录后可写、且只能编辑自己文章的博客。包含 19-1 的 Blog 基础功能和 19-5 的 Protected Blog 权限要求。

## 功能

- 首页按 `date_added` 倒序显示所有文章，公开可读。
- 详情页展示标题、正文、作者和发表时间，公开可读。
- 登录用户可以新建文章；作者由视图设置为当前登录用户，表单不暴露作者字段。
- 只有文章作者可以编辑自己的文章；其他登录用户编辑时返回 403。
- 未登录用户访问新建/编辑会被重定向到登录页。
- Django admin 支持超级用户管理文章和用户。
- 10 个自动化测试覆盖公开读、登录保护、作者校验、表单校验、404 和排序。

## 演示账号（仅本地开发）

| 用户名 | 密码 | 角色 |
|---|---|---|
| `admin` | `admin12345` | 超级用户 |
| `alice` | `alice12345` | 普通用户 |
| `bob` | `bob12345` | 普通用户 |

数据库 `db.sqlite3` 已包含 3 个用户和 4 篇示例文章；`seed_demo.py` 可以重建这些数据。**这些密码只用于课程演示，不能用于部署。**

## 环境

本机验证：Windows 11、Python 3.14.7、Django 6.0.11、SQLite。

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python seed_demo.py
python manage.py test
python manage.py runserver
```

打开 <http://127.0.0.1:8000/> 查看首页，<http://127.0.0.1:8000/admin/> 进入后台。

## 路由

| URL | 权限 |
|---|---|
| `/` | 公开，文章列表 |
| `/post/<pk>/` | 公开，文章详情 |
| `/post/new/` | 登录用户可以新建 |
| `/post/<pk>/edit/` | 仅作者本人可以编辑 |
| `/accounts/login/` | 登录页 |
| `/admin/` | 超级用户后台 |

## 结构

```text
.
├─ manage.py
├─ Blog/                  # settings、urls、wsgi/asgi
├─ blogs/
│  ├─ models.py           # BlogPost(title, text, date_added, author)
│  ├─ forms.py            # BlogPostForm
│  ├─ views.py            # list/detail/new/edit + 权限
│  ├─ admin.py
│  ├─ urls.py
│  ├─ tests.py            # 10 个测试
│  ├─ migrations/
│  └─ templates/          # base、列表、详情、表单、登录
├─ seed_demo.py           # 重建演示用户和文章
├─ db.sqlite3             # 演示数据库
├─ results/               # test/check 输出与结构图
├─ requirements.txt
└─ README.md
```

## 说明

- 开发设置使用 `DEBUG=True`、写在代码里的 `SECRET_KEY` 和 SQLite；部署时应改为环境变量、`DEBUG=False`、HTTPS 和 PostgreSQL。
- 目前没有自助注册页、分页、搜索和删除功能；用户由 admin 创建。
- 实验报告含个人信息，单独在畅课平台提交，不纳入公开仓库。
- GitHub 仓库：<https://github.com/CatChen7bit/szu-python-project3>。
