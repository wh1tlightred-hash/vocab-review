# 个人账号与跨设备同步

未填 Supabase 配置时，个人登录关闭；已填配置时，也只有服务端授权的账号能读写个人数据。GitHub Pages 仍是公开网站；**只有个人库的读写由 Supabase 限制**。不把整本题库、题图、笔记、账号或真实学习记录提交到代码仓库。

## 一次性开通

如果站点已接入专用项目，可直接看下方验收步骤，不需要重复运行迁移或重新创建账号。

1. 选用你自己的独立 Supabase 项目，开启 Data API，把 `public` 保留在公开的 API schema 中。**不要**把 `tem4_private` 加进去。此迁移是为新项目写的，不要在已有同名表或函数的库里覆盖执行。
2. 在 Auth 设置中保留邮箱密码登录，关闭 **Allow new users to sign up** 和匿名登录，关闭不用的第三方登录。到 Authentication → Users 由管理员创建并确认唯一的个人账号，设置独立强密码，复制用户的 **UUID**。不要把密码或 UUID 写到前端。
3. 在该项目 SQL Editor 里完整执行一次 [001_tem4.sql](migrations/001_tem4.sql)。此时白名单还是空的，连已登录的账号也不能获得权限。再单独在 SQL Editor 执行下面两句，把占位符改成上一步的 UUID；不要把替换后的脚本提交到仓库。
   ```sql
   insert into tem4_private.owner (owner_id) values ('在这里替换为用户UUID'::uuid);
   select count(*) as provisioned from tem4_private.owner; -- 应为 1
   ```
   主键约束限制仅有一位所有者，外键要求该账号真实存在。普通登录用户不能自行登记、改绑或删除所有者。不要为了换账号删除这行：删除会级联清空同步记录。
4. 在项目的 Connect / API Keys 页面找到项目 URL 和 **Publishable key**，只把这两个公开值填入 [index.html](../index.html) 的标签。不要填 Secret key、service_role、数据库密码、个人令牌或旧版 JWT。
   ```html
   <script defer src="app/auth.js" data-url="https://项目引用.supabase.co" data-key="sb_publishable_替换为公开密钥"></script>
   ```
   仅支持标准托管项目的 HTTPS URL，不含路径。空配置、其他域名和不符合格式的密钥都不会触发登录请求。前端格式检查不能代替后端权限。
5. 先在可信设备上通过本地 HTTP 服务预览。正式发布时请使用 HTTPS，网站同源的其他项目和脚本也必须可信。测试通过后再导入有权使用的个人资料。

## 开通后验收

- 无痕窗口未登录时只能看到公开内容。用没有加入白名单的测试用户登录，不能加载或修改任何个人记录。可在隔离测试项目中用管理员创建第二个用户验收，无须开启公开注册。
- 确认地址是自己的正式 HTTPS 站点，再由本人输入密码，不要在聊天里分享密码。用所有者账号登录，在浏览器 A 新增一条不含隐私的测试笔记。看到同步完成后，浏览器 B 登录同一账号并同步，确认笔记出现。B 移除测试笔记后，在 A 手动同步，确认笔记也消失。刷新已登录页面检查会话仍可用。
- 保持页面打开，浏览器断网后作答，检查待同步提示。恢复网络后同步，再在另一设备查看。退出登录后应只见公开预览；不要在共享电脑上使用个人库。
- 仅能登录而加载个人库失败时，依次检查项目 URL、公开密钥、授权 UUID、Data API 是否已启用、迁移是否完整执行、浏览器是否允许 IndexedDB。不要通过关闭 RLS 或公开私有表来绕过错误。

## 保存与隐私边界

- `public.tem4_sync` 以调用者权限执行。它从已验证会话取 `auth.uid()`，检查唯一所有者，再在同一事务里读取或写入。两张私有表均开启 RLS。匿名角色没有执行 RPC 的权限。浏览器不持有管理员密钥。
- 工作台通过 `TEM4Auth.save(state)` 保存按记录 ID 分组的对象：个人练习题、知识点、错题、作答流水、笔记等。统计由流水计算，老词库页面自身的本地设置不会自动迁移。仅同步发生变化的记录，每批至多 1,000 条。服务器用版本号拒绝陈旧写入，客户端先取回增量再重试。同一条记录都含 `updatedAt` 时保留时间较新的版本，否则后同步的写入优先。建议校准设备时钟，避免两台设备同时编辑同一条记录。手动同步或重新登录可以拉取其他设备的新记录。
- 仅已通过服务器验证的账号能在应用中读取对应的待传队列。会话令牌存于当前浏览器的 sessionStorage，密码不保存。已登录页面即使临时掉线也会把改动按项目和账号分开存入 IndexedDB；恢复网络或同账号再次登录时重试。初次登录和刷新页面后的身份验证需要联网。这不是可离线冷启动的应用。
- 退出会清除当前页面会话并尝试撤销当前登录，不会丢弃尚未同步的改动。设备端待传数据**不是加密保险箱**，同源脚本和可使用此浏览器配置的人有可能读取。等同步成功后再清理网站数据；清理前仍未上传的改动会丢失。断网退出不会保证服务端令牌立即失效。
- 后端访问控制不等于端到端加密。项目管理员能看见数据库内容。旧站、公开源码及公开提交历史不受此登录保护；若要整站仅自己可打开，需另用带服务端访问控制的托管方式。

## 可复现的本地测试

以下示例需 Node.js 22+ 与 npm，在仓库根目录执行（Bash）。依赖仅装入临时目录，不加入网页。测试使用临时 PostgreSQL 实例和模拟的 Auth、HTTP、IndexedDB，不会创建远程账号，也不会连接真实 Supabase 项目。

```sh
T="$(mktemp -d)"
npm install --prefix "$T" --ignore-scripts --no-audit --no-fund @electric-sql/pglite@0.6.3 fake-indexeddb@6.2.9
cp supabase/tests/integration.mjs "$T/"
node "$T/integration.mjs" "$PWD"
```

测试覆盖：无所有者、匿名与非所有者拒绝、唯一性和改绑限制、并发写入与增量合并、断网队列、刷新会话、篡改本地账号信息、跨设备删除、1,100 条约 4.5 MB 样例、撤销权限。真实项目仍需按上方步骤验收网络、认证与部署配置。

官方说明：[认证开关](https://supabase.com/docs/guides/auth/general-configuration) · [公开和私密密钥](https://supabase.com/docs/guides/getting-started/api-keys) · [RLS](https://supabase.com/docs/guides/database/postgres/row-level-security)
