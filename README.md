# DCIM 机房动环监控演示系统

> 基于 CentOS 8 + Nginx + Flask + Maria DB 的运维项目，实现温湿度数据的自动采集、存储与实时展示。

## 一、项目概述

模拟数据中心环境监控系统：采集端每 3 秒生成一条温湿度数据，通过 API 写入数据库，前端页面每 3 秒自动刷新并展示，超阈值数据标红告警。

虚拟机 IP： 192.168.x.x （NAT 模式，DHCP 自动分配）。

## 二、技术栈与环境

本项目基于 **CentOS**，Web服务使用**Nginx**，后端由 **Flask** 提供 API，数据存储在 **MariaDB** 中。

| 组件    | 版本    | 作用                  |
| ------- | ------- | --------------------- |
| CentOS  | 8.1     | 操作系统              |
| Nginx   | 1.14.1  | Web 服务器 / 反向代理 |
| Python  | 3.6     | 运行后端程序          |
| Flask   | 2.0.3   | 提供 API 接口         |
| MariaDB | 10.3.17 | 存储温湿度数据        |

## 三、 系统架构

```mermaid 
graph LR
    A[report.py 定时上报] -->|POST| B[Nginx 80端口]
    C[浏览器首页] -->|GET /api/env| B
    B -->|/api/ 反向代理| D[Flask 5000端口]
    B -->|/ 静态文件| C
    D --> E[(MariaDB dcim库)]
```

整条链路为：物理机浏览器 → Nginx (80 端口) → Flask (5000 端口) → MariaDB。

Nginx 按路径分拣：`/` 返回静态首页，`/api` 反向代理到后端；前端通过`fetch('/api/env')`定时拉取数据。

## 四、 实施过程

### 环境准备

网络由桥接模式改为 NAT，解决了校园网或者宿舍限制接入设备数量问题拿不到 IP 。而桥接模式的意思是让虚拟机像局域网里有一台独立真实的电脑一样，自己从路由器要一个 IP 。在 NAT 情况下同样可以进行该实验，通过 NAT 下让虚拟机共享宿主 IP 上网。

```bash
dnf repolist
dnf install -y nginx mariadb-server
systemctl enable --now nginx
```

### 数据库设计

创建 dcim 库与 env_data 表，包含 id、 device、 temp、 humidity、 created_at 五个字段；

创建程序专用账号 ops 并授权，避免使用 root。

```sql
CREAT DATABSE dcim CHARACTER SET utf8mb4；
USE dcim;
CREATE TABLE env_data (
  id INT AUTO_INCREMENT PRIMARY KEY,
  device VARCHAR(50),
  temp DECIMAL(5,2),
  humidity DECIMAL(5,2),
  created_at DATETIME DEFAULT NOW()
);
CREATE USER 'ops'@'%' IDENTIFIED BY 'YOUR_DB_PASSWORD';
GRANT ALL ON dcim.* TO 'ops'@'%';
FLUSH PRIVILEGES;
```

###  API 服务

app.py 用 Flask 提供两个接口，公用路径 `/api_env`: POST  写入数据，GET 查询最近 20 条。监听`127.0.0.1:5000`,不对外暴露。因系统 Python 3.6 较旧，Flask 固定为2.0.3；用阿里云源安装成功。

```bash
systemctl enable --now dcim-api
systemctl --no-pager status dcim-api
```

### 定时上报与监控页面

report.py 每 3 秒生成随机温湿度并 POST 到 API，注册为` dcim-report.service`设开机自启。

首页用 JavaScript 的`fetch('/api/env')`定时拉取数据渲染成表格，超温或高湿的行标红警告。

```bash
curl http://127.0.0.1/api/env
```

## 五、 故障排查记录

### 问题一： 配置正确却一直返回 404

**现象**：curl 访问`/api/env`返回 Nginx 的 404 界面。

**排查**：查日志确认 Flask 服务正常；检查 dcim.conf 语法正确、conf.d 目录无冲突文件。

**根因**：用`nginx -T` dump 出实际加载的配置，发现`/etc/nginx/nginx.conf`主文件里有`listen 80 default_server`的server块，用纯 IP 访问时请求被他接走，而它没有`/api/`转发规则。

**解决**：重写精简版 nginx.conf，删除默认 server 块，让 dcim.conf 成为唯一配置，`nginx -t`通过后`systemctl restart nginx`，curl 返回 200 OK。

### 问题二： 重启后物理机访问 502

**现象**：关机重启后浏览器显示 502 Bad Gateway。

**根因**：Flask 用  nohup 手动启动，不随开机自启；SELinux 重启后回到 Enforcing，拦截 Nginx 连接 5000 端口。

**解决**：注册`dcim-api.service`设为开机自启；执行`setsebool -P httpd_can_network_connect 1`永久放行 SELinux。

**验证**：reboot 后不敲任何命令，浏览器仍能访问，确认 Nginx、 MariaDB、 Flask、上报脚本全部自启到位。
## 六、 成果展示
监控页面，数据每 3 秒自动刷新，超阈值行标红：
![机房动环监控页面](monitor.png)
API 返回的 JSON  数据：
![API返回的 JSON 数据](api-response.png)
服务运行状态：
![dcim-api 服务运行状态](service-status.png)
