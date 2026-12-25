# todo-flex

[![在线演示](https://img.shields.io/badge/%F0%9F%9A%80-在线演示-0891b2?style=flat-square)](https://flex.huberyyang.site/)
[![star badge](https://img.shields.io/static/v1?label=%F0%9F%8C%9F&message=If%20Useful&style=flat-square&color=BC4E99)](https://github.com/HuberyYang-Space/todo-flex)
[![license](https://img.shields.io/github/license/HuberyYang-Space/todo-flex?style=flat-square)](https://opensource.org/license/MIT)

todo-flex（Flex 演示）是 HuberyYang Studio（HuberyYang 工作室）的开源交互作品。调一调 CSS Flexbox 属性，就能逐步算出每个盒子的尺寸，再和浏览器实际渲染的结果对照。

在线演示：**[flex.huberyyang.site](https://flex.huberyyang.site/)**

## 试一试，盒子 A 为什么会变成 536px？

1. 打开在线演示。默认容器宽 720px，三个盒子各宽 80px，两个间隙各占 12px。剩余空间是 `720 − 3 × 80 − 2 × 12 = 456px`。
2. 选中盒子 A，把它的 `flex-grow` 从 `0` 调到 `1`。B 和 C 保持为 `0`，所以 A 分到全部 456px，宽度变成 `80 + 456 = 536px`。
3. 在「理论值与实际值」面板打开「推导过程」，看公式如何代入。切回「明细」，对照三个盒子的浏览器实测宽度。

原 GitHub Pages 的分享链接可将 `https://huberyyang-space.github.io/todo-flex/` 换成 `https://flex.huberyyang.site/`，保留问号及其后的全部参数。之前添加到主屏幕的用户，请从新站重新添加。

## 🤔 为什么再做一个

现有的 Flexbox 演示工具几乎都在演示对齐，而开发里真正卡住人的问题大多出在尺寸侧：

- `flex: 1` 为什么没把空间等分
- `min-width: auto` 为什么让子元素撑爆了容器
- `flex-basis: 0` 和 `auto` 到底差在哪

todo-flex 把浏览器藏起来的这段计算摊开：

- 剩余空间用斜纹画在演示区里，改 `justify-content` 就能看到它是怎么被切分的
- 每一行同时给出实际值和理论值：实际值来自浏览器渲染观测，理论值来自一套零 DOM 依赖的纯函数推导
- 两个值对不上时直接说明是哪条规则介入了：`min-width: auto` 撑住了内容固有尺寸、同一行的盒子被它连带挤小、换行位置因此变了；归不到已知规则的，如实说归不到。`margin: auto` 吃掉剩余空间时也会单独提示
- 选中一个盒子，就能看到它从 `flex-basis` 到最终尺寸的每一步：本行剩余空间怎么算、grow 怎么分、shrink 怎么按 basis 加权分摊，代入的数字照着算得出结果
- 布局实时编码进地址栏，复制链接就能把当前画面原样分享出去

演示区是真实 DOM 加真实 CSS flex 渲染，没有用 JS 去算盒子位置，所以右栏输出的那段 CSS 复制进项目是真能复现的。`flex-basis` 输入框也只收放进 `flex` 简写后仍然成立的写法：简写遇到某些值会整条失效，而演示区用的单项属性只丢 basis，收下这种值两边就对不上了。

如果你只是想看 `justify-content` 的几个取值长什么样，MDN 或 Flexbox Froggy 更快，不必打开它。

## 🎛 能调什么

容器：`display` `flex-direction` `flex-wrap` `justify-content` `align-items` `align-content` `row-gap` `column-gap`，宽高用滑块调，也可以拖演示区右下角的手柄。

盒子：`flex-grow` `flex-shrink` `flex-basis` `order` `align-self`、内容固有尺寸、`min-width: auto` 与 `margin: auto` 开关，另有 `flex` 简写预设（`1` / `auto` / `initial` / `none`）。

调完右栏实时输出带高亮的 CSS，一键复制。

## 🧱 技术栈

Vue 3（`script setup`）· Vite · TypeScript · UnoCSS · VueUse · GSAP Flip · Shiki · Vitest · [@antfu/eslint-config](https://github.com/antfu/eslint-config)

推导引擎住在 [`src/core/`](./src/core)，零 DOM 依赖，连 Vue 都不 import，全部由单元测试驱动。理论值那一侧的可信度就建立在这上面。

## 本地运行

使用 Node.js 24 或更高版本，pnpm 版本见 [package.json](./package.json) 的 `packageManager`。

```sh
pnpm install --frozen-lockfile
pnpm dev
```

开发服务器会自动打开浏览器。也可以直接访问终端显示的本地地址。

`pnpm test` 运行单元测试，`pnpm lint` 检查代码，`pnpm build` 执行类型检查、生产构建和安装资源校验。

## 📜 许可证

MIT License © 2026 [Hubery Yang](https://github.com/Hub-yang)
