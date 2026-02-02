# OpenClaw Skills

A collection of custom skills for OpenClaw - built for automation, scraping, and business operations.

## Available Skills

| Skill | Description | Status |
|-------|-------------|--------|
| 🕷️ [apify](apify/) | Web scraping at scale using Apify actors | ✅ Ready |
| 🔒 [security](security/) | Daily security auditing and monitoring | ✅ Ready |

## Installation

```bash
# Clone the repo
git clone https://github.com/bigmoneynerd/openclaw-skills.git

# Install a skill
cp -r openclaw-skills/apify ~/.openclaw/workspace/skills/

# Or use clawhub (when published)
clawhub install bigmoneynerd/openclaw-skills/apify
```

## Skill Structure

```
skill-name/
├── SKILL.md           # Documentation and metadata
├── __init__.py        # Python package init
├── client.py          # Main client class (optional)
└── scripts/           # CLI scripts
    └── script.py
```

## Contributing

1. Create a new skill directory
2. Add SKILL.md with proper metadata
3. Include working scripts
4. Test thoroughly
5. Submit PR

## Roadmap

- [ ] brave - Brave Search API integration
- [ ] linkedin - LinkedIn automation
- [ ] gmail - Gmail monitoring and automation
- [ ] calendar - Enhanced calendar intelligence
- [ ] jobs - Job hunt automation
- [ ] content - Content idea mining

## License

MIT - Use freely, contribute back.

Built by [Blaine Glynn](https://github.com/bigmoneynerd) + Midas 🤖
