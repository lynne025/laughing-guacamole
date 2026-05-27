
概述
搜索 API 允许机器人在其授权的页面范围内进行智能搜索。该接口支持全文搜索和语义搜索，返回相关的页面结果。
接口详情
搜索页面
在机器人授权的页面范围内搜索相关内容。
请求方式： ​​​​POST /v1/search​​​​
请求头：
Plain Text
1
Authorization: Bearer your_bot_token_here
2
Content-Type: application/json
请求参数：
参数
类型
必填
描述
默认值
​​​​query​​​​
​​​​string​​​​
否
搜索关键词
​​​​""​​​​
​​​​start_cursor​​​​
​​​​string​​​​
否
分页游标，用于获取下一页结果
-
​​​​page_size​​​​
​​​​number​​​​
否
每页返回的结果数量，范围 1-100
​​​​10​​​​
请求示例：
JSON
1
{
2
  "query": "项目计划",
3
  "start_cursor": "eyJvZmZzZXQiOjEwfQ==",
4
  "page_size": 20
5
}
响应格式：
JSON
1
{
2
  "object": "list",
3
  "results": [
4
    {
5
      "object": "page",
6
      "id": "a1b2c3d4-5678-9012-3456-789012345678",
7
      "created_time": "2024-01-01T10:00:00.000Z",
8
      "last_edited_time": "2024-01-15T14:30:00.000Z",
9
      "parent": {
10
        "type": "database_id",
11
        "database_id": "d9824bdc-8445-4327-be8b-5b47500af6ce"
12
      },
13
      "archived": false,
14
      "properties": {
15
        "title": {
16
          "type": "title",
17
          "title": [
18
            {
19
              "type": "text",
20
              "text": {
21
                "content": "项目计划文档"
22
              }
23
            }
24
          ]
25
        }
26
      }
27
    }
28
  ],
29
  "next_cursor": "eyJvZmZzZXQiOjIwfQ==",
30
  "has_more": true
31
}
响应对象说明
搜索结果对象
属性
类型
描述
页面结果对象
属性
类型
描述
父级对象类型
页面的父级对象可以是以下几种类型之一：
1. 空间父级
JSON
1
{
2
  "type": "space_id",
3
  "space_id": "workspace-uuid"
4
}
2. 数据库父级
JSON
1
{
2
  "type": "database_id",
3
  "database_id": "database-uuid"
4
}
3. 页面父级
JSON
1
{
2
  "type": "page_id",
3
  "page_id": "page-uuid"
4
}
4. 块父级
JSON
1
{
2
  "type": "block_id",
3
  "block_id": "block-uuid"
4
}
搜索行为
搜索范围
搜索仅限于机器人已授权访问的页面
包括页面标题和页面内容
支持模糊匹配和语义搜索
搜索结果排序
默认按相关性排序
相关性相同时按最后编辑时间降序排列
分页机制
使用 Base64 编码的 JSON 游标进行分页
游标包含偏移量信息：​​​​{"offset": 20}​​​​
最大页面大小为 100 项
使用示例
基础搜索
Plain Text
1
curl -X POST https://api.flowus.cn/v1/search \
2
  -H "Authorization: Bearer your_bot_token" \
3
  -H "Content-Type: application/json" \
4
  -d '{
5
    "query": "会议记录",
6
    "page_size": 10
7
  }'
分页搜索
Plain Text
1
# 获取第一页
2
curl -X POST https://api.flowus.cn/v1/search \
3
  -H "Authorization: Bearer your_bot_token" \
4
  -H "Content-Type: application/json" \
5
  -d '{
6
    "query": "项目",
7
    "page_size": 20
8
  }'
9
​
10
# 获取下一页（使用返回的 next_cursor）
11
curl -X POST https://api.flowus.cn/v1/search \
12
  -H "Authorization: Bearer your_bot_token" \
13
  -H "Content-Type: application/json" \
14
  -d '{
15
    "query": "项目",
16
    "start_cursor": "eyJvZmZzZXQiOjIwfQ==",
17
    "page_size": 20
18
  }'
空查询搜索
Plain Text
1
# 返回所有授权页面
2
curl -X POST https://api.flowus.cn/v1/search \
3
  -H "Authorization: Bearer your_bot_token" \
4
  -H "Content-Type: application/json" \
5
  -d '{
6
    "query": "",
7
    "page_size": 50
8
  }'
错误处理
常见错误代码
状态码
错误代码
描述
400
​​​​validation_error​​​​
请求参数格式错误
401
​​​​unauthorized​​​​
未提供有效的认证 Token
403
​​​​forbidden​​​​
机器人没有搜索权限
429
​​​​rate_limit​​​​
请求频率超过限制
错误响应示例
JSON
1
{
2
  "object": "error",
3
  "status": 400,
4
  "code": "validation_error",
5
  "message": "page_size 必须在 1 到 100 之间"
6
}
权限要求
机器人必须具有 ​​​​readContent​​​​ 权限
只能搜索机器人已授权访问的页面
搜索结果会自动过滤掉无权限访问的页面
