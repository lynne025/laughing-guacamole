
块 API 文档
概述
Blocks API 提供了类似 Notion 的块管理能力，包括获取、创建、更新和删除各种类型的内容块。支持段落、标题、列表、多媒体、布局等多种块类型，以及完整的颜色和格式化功能。
基础信息
API 版本
Plain Text
复制

1
v1
基础 URL
正式环境
Plain Text
复制

1
https://api.flowus.cn/v1
测试环境
Plain Text
复制

1
https://api-test.allflow.cn/v1
认证
所有 API 请求都需要在 Authorization 头中包含有效的机器人令牌：
HTTP
复制

1
Authorization: Bearer <bot_token>
获取机器人令牌： 请参考 插件开发指南 了解如何创建集成应用和获取机器人访问令牌。
API 接口
1. 获取单个块
获取指定块的详细信息。
请求
HTTP
复制

1
GET /v1/blocks/{block_id}
路径参数
​​​​block_id​​​​ (string, 必填): 要获取的块ID
响应示例
JSON
复制

1
{
2
  "object": "block",
3
  "id": "550e8400-e29b-41d4-a716-446655440000",
4
  "parent": {
5
    "type": "block_id",
6
    "block_id": "550e8400-e29b-41d4-a716-446655440001"
7
  },
8
  "created_time": "2023-12-01T10:00:00.000Z",
9
  "created_by": {
10
    "object": "user",
11
    "id": "user-550e8400-e29b-41d4-a716-446655440000"
12
  },
13
  "last_edited_time": "2023-12-01T10:30:00.000Z",
14
  "last_edited_by": {
15
    "object": "user",
16
    "id": "user-550e8400-e29b-41d4-a716-446655440001"
17
  },
18
  "archived": false,
19
  "has_children": true,
20
  "type": "paragraph",
21
  "data": {
22
    "rich_text": [
23
      {
24
        "type": "text",
25
        "text": {
26
          "content": "这是一个段落块",
27
          "link": null
28
        },
29
        "annotations": {
30
          "bold": false,
31
          "italic": false,
32
          "strikethrough": false,
33
          "underline": false,
34
          "code": false,
35
          "color": "default"
36
        },
37
        "plain_text": "这是一个段落块",
38
        "href": null
39
      }
40
    ],
41
    "text_color": "default",
42
    "background_color": "default"
43
  }
44
}
2. 获取块的子块
获取指定块的直接子块列表，支持分页。
请求
HTTP
复制

1
GET /v1/blocks/{block_id}/children
路径参数
​​​​block_id​​​​ (string, 必填): 父块ID
查询参数
​​​​page_size​​​​ (integer, 可选): 每页返回的块数量，取值范围 1-100，默认 50
​​​​start_cursor​​​​ (string, 可选): 分页游标，使用子块的ID作为游标值
响应示例
JSON
复制

1
{
2
  "object": "list",
3
  "results": [
4
    {
5
      "object": "block",
6
      "id": "550e8400-e29b-41d4-a716-446655440002",
7
      "type": "paragraph",
8
      "data": {
9
        "rich_text": [
10
          {
11
            "type": "text",
12
            "text": {
13
              "content": "子块内容",
14
              "link": null
15
            }
16
          }
17
        ],
18
        "text_color": "default",
19
        "background_color": "default"
20
      }
21
    }
22
  ],
23
  "next_cursor": "550e8400-e29b-41d4-a716-446655440002",
24
  "has_more": true,
25
  "type": "block",
26
  "block": {}
27
}
3. 追加子块
向指定块追加一个或多个子块。
请求
HTTP
复制

1
PATCH /v1/blocks/{block_id}/children
路径参数
​​​​block_id​​​​ (string, 必填): 父块ID
请求体
JSON
复制

1
{
2
  "children": [
3
    {
4
      "type": "paragraph",
5
      "data": {
6
        "rich_text": [
7
          {
8
            "type": "text",
9
            "text": {
10
              "content": "新段落内容",
11
              "link": null
12
            },
13
            "annotations": {
14
              "bold": false,
15
              "italic": false,
16
              "strikethrough": false,
17
              "underline": false,
18
              "code": false,
19
              "color": "default"
20
            }
21
          }
22
        ],
23
        "text_color": "blue",
24
        "background_color": "yellow"
25
      }
26
    }
27
  ]
28
}
限制
单次最多创建 100 个子块
每个子块必须指定有效的类型
响应示例
JSON
复制

1
{
2
  "object": "list",
3
  "results": [
4
    {
5
      "object": "block",
6
      "id": "550e8400-e29b-41d4-a716-446655440003",
7
      "type": "paragraph",
8
      "data": {
9
        "rich_text": [
10
          {
11
            "type": "text",
12
            "text": {
13
              "content": "新段落内容",
14
              "link": null
15
            }
16
          }
17
        ],
18
        "text_color": "blue",
19
        "background_color": "yellow"
20
      }
21
    }
22
  ],
23
  "next_cursor": null,
24
  "has_more": false,
25
  "type": "block",
26
  "block": {}
27
}
4. 更新块
更新现有块的内容、类型或属性。
请求
HTTP
复制

1
PATCH /v1/blocks/{block_id}
路径参数
​​​​block_id​​​​ (string, 必填): 要更新的块ID
4.1 更新块内容
请求体示例
JSON
复制

1
{
2
  "data": {
3
    "rich_text": [
4
      {
5
        "type": "text",
6
        "text": {
7
          "content": "更新后的段落内容",
8
          "link": null
9
        },
10
        "annotations": {
11
          "bold": true,
12
          "italic": false,
13
          "strikethrough": false,
14
          "underline": false,
15
          "code": false,
16
          "color": "red"
17
        }
18
      }
19
    ],
20
    "text_color": "red",
21
    "background_color": "yellow"
22
  }
23
}
4.2 更改块类型
请求体示例
JSON
复制

1
{
2
  "type": "heading_1",
3
  "data": {
4
    "rich_text": [
5
      {
6
        "type": "text",
7
        "text": {
8
          "content": "现在是一级标题",
9
          "link": null
10
        },
11
        "annotations": {
12
          "bold": true,
13
          "italic": false,
14
          "strikethrough": false,
15
          "underline": false,
16
          "code": false,
17
          "color": "default"
18
        }
19
      }
20
    ],
21
    "text_color": "blue",
22
    "background_color": "default"
23
  }
24
}
4.3 归档块
请求体示例
JSON
复制

1
{
2
  "archived": true
3
}
响应示例
JSON
复制

1
{
2
  "object": "block",
3
  "id": "550e8400-e29b-41d4-a716-446655440000",
4
  "type": "heading_1",
5
  "data": {
6
    "rich_text": [
7
      {
8
        "type": "text",
9
        "text": {
10
          "content": "现在是一级标题",
11
          "link": null
12
        }
13
      }
14
    ],
15
    "text_color": "blue",
16
    "background_color": "default"
17
  }
18
}
5. 删除块
删除指定块及其所有子块。此操作不可逆。
请求
HTTP
复制

1
DELETE /v1/blocks/{block_id}
路径参数
​​​​block_id​​​​ (string, 必填): 要删除的块ID
响应示例
JSON
复制

1
{
2
  "object": "block",
3
  "id": "550e8400-e29b-41d4-a716-446655440000",
4
  "deleted": true
5
}
支持的块类型
FlowUs Blocks API 支持丰富的块类型，涵盖文本、媒体、布局等各种内容形式：
块类型概览
类别
块类型
说明
文本块
​​​​paragraph​​​​, ​​​​heading_1/2/3​​​​, ​​​​bulleted_list_item​​​​, ​​​​numbered_list_item​​​​, ​​​​to_do​​​​, ​​​​quote​​​​, ​​​​toggle​​​​
基础文本内容块，支持富文本格式和颜色
颜色支持
所有文本类块类型都支持双层颜色系统：
块级别颜色：​​​​text_color​​​​ 和 ​​​​background_color​​​​
富文本级别颜色：​​​​annotations.color​​​​
支持的颜色值：​​​​default​​​​, ​​​​gray​​​​, ​​​​brown​​​​, ​​​​orange​​​​, ​​​​yellow​​​​, ​​​​green​​​​, ​​​​blue​​​​, ​​​​purple​​​​, ​​​​pink​​​​, ​​​​red​​​​
详细说明： 每种块类型的具体对象结构、属性定义和使用示例，请参考 Block 对象实体文档。
富文本对象
富文本对象用于表示格式化的文本内容，支持以下类型：
支持的富文本类型
类型
描述
用途
​​​​text​​​​
基础文本内容
支持链接、格式化（粗体、斜体、删除线、下划线、代码、颜色）
​​​​mention​​​​
提及对象
用户提及 (@用户)、页面提及、日期提及
​​​​equation​​​​
数学公式
LaTeX 格式的数学表达式
格式化支持
所有富文本类型都支持 ​​​​annotations​​​​ 格式化：
样式：​​​​bold​​​​, ​​​​italic​​​​, ​​​​strikethrough​​​​, ​​​​underline​​​​, ​​​​code​​​​
颜色：​​​​color​​​​ (支持所有标准颜色值)
链接：​​​​href​​​​ 和 ​​​​text.link​​​​
详细说明： 富文本对象的完整结构定义和使用示例，请参考 Block 对象实体文档。
使用示例
创建复杂内容结构
HTTP
复制

1
PATCH /v1/blocks/parent-block-id/children
2
Authorization: Bearer your_bot_token
3
Content-Type: application/json
4
​
5
{
6
  "children": [
7
    {
8
      "type": "heading_1",
9
      "data": {
10
        "rich_text": [
11
          {
12
            "type": "text",
13
            "text": {
14
              "content": "项目文档",
15
              "link": null
16
            },
17
            "annotations": {
18
              "bold": true,
19
              "color": "blue"
20
            }
21
          }
22
        ],
23
        "text_color": "blue",
24
        "background_color": "default"
25
      }
26
    },
27
    {
28
      "type": "callout",
29
      "data": {
30
        "rich_text": [
31
          {
32
            "type": "text",
33
            "text": {
34
              "content": "这是一个重要提示，请仔细阅读！",
35
              "link": null
36
            }
37
          }
38
        ],
39
        "icon": {
40
          "emoji": "⚠️"
41
        },
42
        "text_color": "default",
43
        "background_color": "yellow"
44
      }
45
    },
46
    {
47
      "type": "paragraph",
48
      "data": {
49
        "rich_text": [
50
          {
51
            "type": "text",
52
            "text": {
53
              "content": "项目负责人：",
54
              "link": null
55
            }
56
          },
57
          {
58
            "type": "mention",
59
            "mention": {
60
              "type": "user",
61
              "user": {
62
                "id": "user-123"
63
              }
64
            }
65
          },
66
          {
67
            "type": "text",
68
            "text": {
69
              "content": "，完成时间：",
70
              "link": null
71
            }
72
          },
73
          {
74
            "type": "mention",
75
            "mention": {
76
              "type": "date",
77
              "date": {
78
                "start": "2023-12-31",
79
                "end": null,
80
                "time_zone": null
81
              }
82
            }
83
          }
84
        ],
85
        "text_color": "default",
86
        "background_color": "default"
87
      }
88
    },
89
    {
90
      "type": "to_do",
91
      "data": {
92
        "rich_text": [
93
          {
94
            "type": "text",
95
            "text": {
96
              "content": "完成需求分析",
97
              "link": null
98
            }
99
          }
100
        ],
101
        "checked": true,
102
        "text_color": "green",
103
        "background_color": "default"
104
      }
105
    },
106
    {
107
      "type": "to_do",
108
      "data": {
109
        "rich_text": [
110
          {
111
            "type": "text",
112
            "text": {
113
              "content": "完成代码开发",
114
              "link": null
115
            }
116
          }
117
        ],
118
        "checked": false,
119
        "text_color": "default",
120
        "background_color": "default"
121
      }
122
    },
123
    {
124
      "type": "code",
125
      "data": {
126
        "rich_text": [
127
          {
128
            "type": "text",
129
            "text": {
130
              "content": "function calculateProgress() {\n  const completed = tasks.filter(t => t.done).length;\n  const total = tasks.length;\n  return (completed / total) * 100;\n}",
131
              "link": null
132
            }
133
          }
134
        ],
135
        "language": "javascript"
136
      }
137
    },
138
    {
139
      "type": "divider",
140
      "data": {}
141
    },
142
    {
143
      "type": "table",
144
      "data": {
145
        "table_width": 3,
146
        "has_column_header": true,
147
        "has_row_header": false
148
      }
149
    }
150
  ]
151
}
更新块内容和颜色
HTTP
复制

1
PATCH /v1/blocks/block-id
2
Authorization: Bearer your_bot_token
3
Content-Type: application/json
4
​
5
{
6
  "data": {
7
    "rich_text": [
8
      {
9
        "type": "text",
10
        "text": {
11
          "content": "这是更新后的内容，",
12
          "link": null
13
        },
14
        "annotations": {
15
          "bold": true,
16
          "color": "red"
17
        }
18
      },
19
      {
20
        "type": "text",
21
        "text": {
22
          "content": "部分文字有特殊格式。",
23
          "link": null
24
        },
25
        "annotations": {
26
          "italic": true,
27
          "underline": true,
28
          "color": "blue"
29
        }
30
      }
31
    ],
32
    "text_color": "default",
33
    "background_color": "yellow"
34
  }
35
}
错误处理
HTTP 状态码
状态码
描述
200
请求成功
400
请求参数错误
401
认证失败，Token无效或已过期
403
权限不足，机器人没有访问权限
404
块不存在或已被删除
422
请求格式正确但包含语义错误
429
请求频率超限
500
服务器错误
错误响应格式
JSON
复制

1
{
2
  "object": "error",
3
  "status": 400,
4
  "code": "validation_error",
5
  "message": "请求参数验证失败",
6
  "details": {
7
    "field": "children",
8
    "reason": "必须提供至少一个子块"
9
  }
10
}
常见错误类型
1. 参数验证错误 (validation_error)
JSON
复制

1
{
2
  "object": "error",
3
  "status": 400,
4
  "code": "validation_error",
5
  "message": "必须提供至少一个子块"
6
}
2. 权限不足 (forbidden)
JSON
复制

1
{
2
  "object": "error",
3
  "status": 403,
4
  "code": "forbidden",
5
  "message": "机器人没有访问此块的权限"
6
}
3. 块不存在 (not_found)
JSON
复制

1
{
2
  "object": "error",
3
  "status": 404,
4
  "code": "not_found",
5
  "message": "指定的块不存在"
6
}
4. 块类型不支持 (unsupported_block_type)
JSON
复制

1
{
2
  "object": "error",
3
  "status": 422,
4
  "code": "unsupported_block_type",
5
  "message": "不支持的块类型: invalid_type"
6
}
API 限制
请求限制
单次创建块数量：最多100个子块
富文本长度：单个富文本段落最大2000字符
嵌套深度：块嵌套深度不超过50层
分页大小：分页查询最大页面大小为100
频率限制
读取操作：每分钟1000次请求
写入操作：每分钟100次请求
批量操作：每分钟10次请求
存储限制
文件大小：单个文件最大100MB
图片尺寸：最大20MB，推荐尺寸不超过4K
总存储：根据空间套餐限制
最佳实践
1. 操作优化
批量操作：一次性创建多个块而不是逐个创建
分页处理：对于大量子块，使用分页获取
合理使用：避免不必要的API调用
2. 错误处理
重试机制：对于临时错误实现合理重试
优雅降级：当某些块类型不支持时提供备选方案
用户反馈：向用户提供清晰的错误信息
3. 内容结构
层次清晰：合理使用标题层级组织内容
格式一致：保持相同类型内容的格式一致性
颜色适度：避免过度使用颜色造成视觉干扰
4. 权限管理
最小权限：机器人只申请必要的权限
权限检查：在操作前检查机器人权限
错误处理：处理权限不足的情况
相关文档
Block 对象实体文档 - 所有块类型的详细对象结构和属性定义
插件开发指南 - 了解如何创建集成应用和获取机器人Token
机器人API详细文档 - 机器人API的完整参考
Pages API文档 - 页面管理API
Database API文档 - 数据库管理API
快速参考
常用块类型创建模板
段落
JSON
复制

1
{
2
  "type": "paragraph",
3
  "data": {
4
    "rich_text": [{"type": "text", "text": {"content": "内容"}}],
5
    "text_color": "default",
6
    "background_color": "default"
7
  }
8
}
标题
JSON
复制

1
{
2
  "type": "heading_1",
3
  "data": {
4
    "rich_text": [{"type": "text", "text": {"content": "标题"}}],
5
    "text_color": "default",
6
    "background_color": "default"
7
  }
8
}
代办事项
JSON
复制

1
{
2
  "type": "to_do",
3
  "data": {
4
    "rich_text": [{"type": "text", "text": {"content": "任务"}}],
5
    "checked": false,
6
    "text_color": "default",
7
    "background_color": "default"
8
  }
9
}
代码块
JSON
复制

1
{
2
  "type": "code",
3
  "data": {
4
    "rich_text": [{"type": "text", "text": {"content": "代码"}}],
5
    "language": "javascript"
6
  }
7
}
标注块
JSON
复制

1
{
2
  "type": "callout",
3
  "data": {
4
    "rich_text": [{"type": "text", "text": {"content": "提示"}}],
5
    "icon": {"emoji": "💡"},
6
    "text_color": "default",
7
    "background_color": "yellow"
8
  }
9
}