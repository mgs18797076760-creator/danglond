# 视频下载器

一个适配手机浏览器的 Flask + yt-dlp 网页工具。

## 本地运行
```bash
pip install -r requirements.txt
python app.py
```

## 部署
仓库包含 Dockerfile 和 Render Blueprint 配置。将 GitHub 仓库连接到支持 Docker 的托管平台后部署，监听端口由环境变量 PORT 提供。

## 使用限制
- 仅下载你拥有权利且平台允许下载的公开内容。
- 不绕过 DRM、登录验证、付费墙或其他访问控制。
- 不同网站会调整接口，yt-dlp 可能需要更新；部分站点、直播、播放列表或地区限制资源可能无法下载。
- 免费主机可能休眠、限时或限制带宽/磁盘；大文件下载可能失败。
- 请勿用于侵犯版权或违反网站服务条款的用途。
