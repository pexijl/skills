# Style Presets

Choose structure, length, and tone based on `style`. Keep `rate` at `"+0%"` unless the user specifies otherwise or asks for style-tuned pacing.

## Preset Matrix

| Style | Best For | Target Length / Duration | Tone | Suggested `rate` |
| --- | --- | --- | --- | --- |
| `podcast` (default) | Commuting, walking, casual review | 800-1,800 CN chars / 450-900 EN words (~3-6 min) | Conversational, warm, clear storytelling | `"+0%"` |
| `brief` | Quick refresher, morning scan | 400-750 CN chars / 220-400 EN words (~1.5-3 min) | Crisp, conclusion-first, top 3 takeaways | `"+5%"` to `"+10%"` |
| `lecture` | Algorithms, system design deep dive | 1,500-3,000 CN chars / 800-1,500 EN words (~5-10 min) | Methodical, structured (context -> derivation -> pitfalls -> recap) | `"-5%"` to `"+0%"` |

When `provider` is `"qwen"` and the user did not supply a custom `instruction`, use these defaults:
- `podcast`: `"用轻松自然的播客聊天语气朗读"` (or `"Read in a relaxed, natural podcast tone"` for English notes)
- `brief`: `"用干练清晰的新闻速览语气朗读"` (or `"Read in a crisp, concise briefing tone"` for English notes)
- `lecture`: `"用沉稳耐心的技术讲解语气朗读"` (or `"Read in a calm, methodical lecture tone"` for English notes)

## Side-by-Side Samples (Source: Stateless JWT Auth)

### 1. `podcast`
> 今天聊聊后端里绕不开的一个概念：无状态 JWT 鉴权。听起来挺学术，其实你可以把它想象成一张带防伪印章的通行证。用户登录成功后，服务端发给他这张证，以后每次来请求，只要出示通行证，服务端拿手里的密钥当场一验真伪就能放行，根本不用去查数据库或者 Redis。

### 2. `brief`
> 用两分钟快速回顾无状态 JWT 鉴权。一句话结论：它用放弃服务端即时踢人能力，换来了零状态存储和低延迟扩展。记住三个核心点：第一，令牌自包含用户信息和签名；第二，多节点只需共享密钥，免去查 Redis 开销；第三，令牌过期前天然有效，不适合强实时注销场景。

### 3. `lecture`
> 这一节系统梳理无状态 HS256 JWT 鉴权，分三部分展开：为什么需要它、三段结构与验签原理，以及生产环境的典型取舍。先看第一部分，传统 Session 模式依赖服务端集中存储会话，在多节点集群、移动端和跨域场景下会带来额外的存储与网络开销……
