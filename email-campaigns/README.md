# Email campaigns: team install

**Claude.ai / Claude desktop:** open the `email-campaigns.skill` file you were sent and click **Save skill**.

**Claude Code:** unzip the folder to `~/.claude/skills/email-campaigns/` (on Windows, `C:\Users\<you>\.claude\skills\`).

**Your TypeSafe key:** create a file outside any shared folder, for example `~/.typesafe.env`, containing one line:

```
TYPESAFE_API_KEY=your-key-here
```

When Claude runs the gate, tell it where the file is. Don't share your key or paste it into chat.

**Then just ask Claude**, for example: "Write a 3-email sequence to Heads of Risk at Kenyan banks about governing AI models" or "Why isn't this email getting replies? Here it is…". The skill loads itself.

Start by opening `examples/kenya-fi-2026-09/kenya-fi-2026-09 - Email Sequence.pdf` to see what a finished campaign looks like.
