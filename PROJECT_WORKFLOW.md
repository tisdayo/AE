# 车辆控制项目中的项目管理、Git 与 SVN 入门

这份文档用我们当前的 ACC 项目来学习软件项目管理。

## 1. 为什么控制工程学生也要学项目管理

汽车行业的控制算法开发并不只是“把控制器写出来”。

真实工作里通常还要处理这些事情：

- 需求从哪里来，如何拆成任务
- 控制策略如何版本化管理
- 参数改了之后怎么追踪
- 试验结果怎么留档
- 多人协作时怎么避免互相覆盖
- 问题修复后如何回溯是哪次修改引入的

所以项目管理和版本管理，是控制工程走向工程化的关键一步。

## 2. 用这个 ACC 项目理解项目管理

把当前项目想象成一家汽车公司的一个小模块：

- `acc_project/models.py`: 车辆和场景模型，相当于被控对象
- `acc_project/controllers.py`: 控制算法，相当于 ACC 控制器核心
- `acc_project/simulation.py`: 仿真与数据记录，相当于 MIL 验证
- `main.py`: 实验入口
- `outputs/acc_results.csv`: 每次仿真的输出结果

一个规范项目，通常要回答 4 个问题：

1. 当前目标是什么
2. 谁改了什么
3. 为什么这样改
4. 改完有没有验证

Git/SVN 主要解决第 2 和第 3 个问题，也帮助第 4 个问题留痕。

## 3. Git 和 SVN 是什么

### Git

Git 是**分布式版本控制系统**。

特点：

- 每个人本地都有完整历史
- 支持分支，适合并行开发
- 提交轻量，适合频繁迭代
- 现在互联网和汽车软件团队里更常见

### SVN

SVN 是**集中式版本控制系统**。

特点：

- 通常围绕中心服务器工作
- 分支和合并相对笨重
- 历史上很多传统企业、老项目用过
- 在部分传统工业环境里仍可能看到

## 4. 先记住最核心的区别

用一句最实用的话理解：

- `Git` 更适合现代协作开发，强调分支、提交、合并
- `SVN` 更像围绕中心仓库顺序提交，流程更线性

如果你未来去汽车行业做控制、软件、智驾、工具链开发，**Git 几乎是必学**。  
SVN 了解概念和基本命令即可。

## 5. 在 ACC 项目里如何做任务拆解

我们把 ACC 项目拆成下面这些里程碑：

### 里程碑 1：跑通基础纵向跟驰

目标：

- 建立主车和前车模型
- 完成安全时距控制
- 输出速度和车距数据

当前状态：已完成第一版。

### 里程碑 2：增强控制器真实性

目标：

- 加入执行器滞后
- 加入加速度限幅和 jerk 限制
- 优化模式切换逻辑

### 里程碑 3：建立测试工况

目标：

- 前车减速工况
- 前车加速驶离工况
- 低速跟停工况
- Cut-in 简化工况

### 里程碑 4：工程化整理

目标：

- 增加配置文件
- 增加日志和结果目录
- 增加测试脚本
- 形成项目说明和简历描述

这就是项目管理里的“任务分解”。

## 6. Git 在这个项目里的典型工作流

下面是最常用、最适合初学者的 Git 工作流。

### 第一步：初始化仓库

```powershell
git init
```

### 第二步：查看当前状态

```powershell
git status
```

### 第三步：把文件加入暂存区

```powershell
git add .
```

### 第四步：提交

```powershell
git commit -m "feat: create initial ACC simulation project"
```

### 第五步：继续开发新功能

例如你要加执行器滞后：

```powershell
git checkout -b feature/actuator-lag
```

开发完后提交：

```powershell
git add .
git commit -m "feat: add first-order actuator lag to ego vehicle model"
```

### 第六步：合并回主分支

```powershell
git checkout main
git merge feature/actuator-lag
```

## 7. 初学者最重要的 Git 概念

### 工作区

你正在改的文件区域。

### 暂存区

准备提交的修改集合。

### 提交

一次有说明的、可回溯的项目快照。

### 分支

一条独立开发线，适合做新功能或试验新思路。

### 合并

把分支上的工作整合回来。

## 8. ACC 项目里什么适合单独提交

你要学会“一个提交只做一件事”。

好的提交示例：

- `feat: add ACC controller with time-gap policy`
- `feat: export simulation results to csv`
- `refactor: separate vehicle model and controller modules`
- `fix: correct gap calculation timing bug`
- `docs: add project workflow notes`

不好的提交示例：

- `update`
- `change code`
- `fix all`

## 9. 什么是好的分支管理

建议你现在先用最简单的方式：

- `main`: 稳定版本
- `feature/...`: 新功能开发
- `fix/...`: 问题修复
- `docs/...`: 文档整理

对这个项目来说，可以这样练习：

- `feature/acc-gap-logic`
- `feature/lead-vehicle-scenarios`
- `feature/plot-results`
- `fix/output-path`
- `docs/project-workflow`

## 10. SVN 的典型思路

如果是 SVN，常见命令会是这样：

```powershell
svn checkout <repo_url>
svn status
svn add .
svn commit -m "add initial ACC simulation"
svn update
```

你可以把它理解成：

- `checkout` 类似把中心仓库拉到本地
- `commit` 是往中心仓库提交
- `update` 是同步别人的改动

但在今天的大多数新项目里，Git 更值得优先学。

## 11. 汽车行业里你真正要形成的习惯

### 习惯 1：先提需求，再改代码

例如：

- 需求：ACC 在前车减速时保持最小时距大于 8 m
- 验证：运行仿真并检查最小车距

### 习惯 2：每次修改都能说明原因

例如：

- 为什么改参数
- 为什么换控制结构
- 为什么增加限幅

### 习惯 3：每次提交都带验证结果

例如提交说明里写：

- 在 lead deceleration case 下通过
- 最小车距 26.6 m
- 平均车距误差 1.71 m

### 习惯 4：输出文件不要随便提交

像仿真结果图、临时 csv、缓存文件，通常应加入忽略列表。

## 12. 建议你记住的 Git 学习顺序

先学这 8 个命令就够用：

1. `git init`
2. `git status`
3. `git add`
4. `git commit`
5. `git log --oneline`
6. `git branch`
7. `git checkout -b <branch>`
8. `git merge`

等你熟了以后，再学：

- `git diff`
- `git restore`
- `git rebase`
- `git stash`
- `git remote`
- `git push`
- `git pull`

## 13. 我们这个项目接下来怎么结合 Git 学

最适合你的方式不是单独背命令，而是每做一个小功能就配一个 Git 练习。

建议路线：

1. 当前版本作为 `initial ACC project`
2. 下一步新建一个分支，加入执行器滞后
3. 再开一个分支，加入新测试工况
4. 再开一个分支，加入绘图和结果分析
5. 最后学习如何查看历史、比较差异、写规范提交信息

这样你学到的是“工程实践里的 Git”，不是孤立命令。

## 14. 下一步最推荐你做什么

等本机安装好 Git 后，我们就直接用这个项目实操：

1. 初始化仓库
2. 添加 `.gitignore`
3. 做第一次提交
4. 创建 `feature/actuator-lag` 分支
5. 在分支上实现新功能
6. 查看 `git diff` 和提交历史

这会是你入门项目管理最顺的一条路。
