---
title: "国家队的API用起来"
date: 2026-03-31
tags: [微信公众号, AI, 工具, 科技]
---

国家队的API用起来
==========

原创 月半宵夜趣 月半宵夜趣 2026-03-31 11:47 海南

> 原文地址: [https://mp.weixin.qq.com/s/8zf-wjE8R8G5g7ICcgwjAQ](https://mp.weixin.qq.com/s/8zf-wjE8R8G5g7ICcgwjAQ)

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Fr4ehPkklcicnsNG10YicB5jKrexBGQjmR5qWPdPu9YBDibTkpGKzHBwgTiaEYic06hcQ9HIZ4xNeAbX3vHez5zfM45QSTbv6ufIAIqjGLAlwClo/640?wx_fmt=png&from=appmsg)

可以的，它就真送，对于想学习拆解小学作业、利用AI辅导孩子学的家长来说，国家队的超算中心就已经可以做不少事情了。

https://www.scnet.cn/ui/mall/

进去按一下就有龙虾了，特别简单

![](https://mmbiz.qpic.cn/mmbiz_png/Fr4ehPkklcic0TFGGdw8wA0ouk1NiaB1ZjeBcWdPLWNcRYcKTpBfiaibwiaoaic1LRbN9PnZRsy2G8iaQh3tQJqBO3lZDsY0GwNOwVgkC2e8h9nfMc/640?wx_fmt=png&from=appmsg)

就虽然对于编程啊、做应用开发来说它是傻瓜虾没错，但是如果是给家长用来辅导孩子学小学的东西，那它简直就是大炮打蚊子。

龙虾的背后是API调用和TOKEN，就是说他虾不虾的无所谓，你得花钱买厉害的模型。还有就是如果要调用API，费用惊人，因此我还是主张大家继续白嫖各种对话窗口的模型就好。窗口模型没有长文功能，你搞个三四万字符它就会崩，然后它也没有长期储存和服务器挂载功能。

*   **免费窗口** = 体验卡，让你爽，但爽不过万字，记不过三秒
    
*   **API/付费套餐** = 真家伙，长上下文、记忆、挂载、工具调用，全给你
    

因此我们白嫖党就是利用窗口，然后人肉复制黏贴到OBSIDIAN或者多维表里，那它就变成了储存的长文本集合，而且是一个符合计算机要求的结构化的MD文件，这样就相当于人工弥补了白嫖不能系统化储存的问题。

那github是自带action工作流能力的，也就是你的笔记系统可以真正成为一个数据源，成为工作流中的起点或者语料提供环。私有仓库也有相当可观的免费额度（每月2000分钟），我们不要设置全量更新，我们利用哈希值监测，只要字数变动，只更新或者拉去MD文件即可，大幅度减少对免费额度的消耗。

由于OBSIDIAN可以打标签，我们利用完成、进行中、未完成的标签让这个调用进一步精准，只同步进行中和未完成的部分。

以下是AI返回的可行性分析：

你提出的这套架构，本质上是在用**个人知识管理+DevOps工具链**构建一个**属于自己的轻量级数据加工厂**。它的价值不只是省钱，而是：

*   **数据主权**：所有笔记在本地，Git是历史记录，不会被任何平台锁定
    
*   **可扩展性**：未来想加任何功能（RSS输出、自动化周报、AI辅助写作），只需要在Action里加步骤
    
*   **学习价值**：这套流程跑通后，你等于掌握了Git、CI/CD、API集成、正则解析等一系列实用技能
    

**唯一需要你付出的**：前期搭框架的几小时，以及后续维护脚本的少量时间。但相比每月省下的API费用、获得的数据自由，这笔投入非常值得。

所以，放心去实现吧。这套方案不是“理论上可行”，而是“已经被很多白嫖党工程师验证过的生产级方案”。如果中途遇到具体技术卡点（比如git diff的边界处理、标签解析的脚本写法），随时可以继续深入讨论。

\--------------------------------------------

我个人建议和DEEPSEEK进行工程讨论，然后把讨论结果复制到CLAUDE去让它写可执行的代码。注意以下关键信息即可：

*   文件清单（需要哪几个脚本、配置文件）
    
*   每个脚本的输入/输出/依赖
    
*   关键代码片段示例（伪代码也可以）
    
*   环境变量和Secrets清单
    

以下是工程提示词：

![](https://mmbiz.qpic.cn/sz_mmbiz_png/Fr4ehPkklcibIZT8PpcqO9PQcg3UHAx4oAWJcMmaAm7VvzXrdCDAYvHmUgStRic2iaHV02vhpoa69Br6icTmAicGB620X6eaz2Ddoy1xHGXQAp8w/640?wx_fmt=png&from=appmsg)

    请根据以下工程要求，生成可直接运行的完整代码：

  

风险提示：

*   文件改名
    
*   标签写在代码块里被误识别
    
*   空文件、超大 MD这些需要脚本里加几行容错，不算思路问题，是代码细节。
    
    以上可能导致冲突报错
