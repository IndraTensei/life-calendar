<h1 align="center">
  📅 Life Calendar
</h1>

<p align="center">
  <b>Visualize your entire life as a grid of weeks.</b>
</p>

<p align="center">
  Each cell is one week. See how many you've lived, how many remain,<br>
  and mark the milestones that matter most.
</p>

<p align="center">
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#features">Features</a> •
  <a href="#milestones">Milestones</a> •
  <a href="#license">License</a>
</p>

---

## Why?

There's a famous poster called "Your Life in Weeks" that shows every week of an 80-year life as a single square on a grid. It's a powerful reminder of how finite time is.

**Life Calendar** brings that concept to your terminal — with colors, statistics, milestones, and a progress bar that shows exactly where you stand.

## Installation

### Quick start (no install)

```bash
curl -fsSL https://raw.githubusercontent.com/IndraTensei/life-calendar/main/life_calendar.py -o life_calendar.py
chmod +x life_calendar.py
./life_calendar.py --birthdate 1995-03-15
```

### Clone and run

```bash
git clone https://github.com/IndraTensei/life-calendar.git
cd life-calendar
python3 life_calendar.py --birthdate 1995-03-15
```

### Install globally

```bash
git clone https://github.com/IndraTensei/life-calendar.git
cd life-calendar
sudo cp life_calendar.py /usr/local/bin/life-calendar
sudo chmod +x /usr/local/bin/life-calendar
life-calendar --birthdate 1995-03-15
```

**Requirements:** Python 3.7+ (no external dependencies)

## Usage

### Basic — see your life grid

```bash
life-calendar --birthdate 1995-03-15
```

This renders a full grid where each row is one year of your life, each cell is one week. Lived weeks are green, the current week is highlighted in yellow, and future weeks are gray.

### With life statistics

```bash
life-calendar --birthdate 1995-03-15 --stats
```

Shows estimated heartbeats, breaths taken, days spent sleeping, meals eaten, and more.

### Custom life expectancy

```bash
life-calendar --birthdate 1990-07-20 --expectancy 90
```

### Add milestones

```bash
life-calendar --birthdate 1995-03-15 --add-milestone "Graduated college" 2017-06-15 education
life-calendar --birthdate 1995-03-15 --add-milestone "First job" 2018-01-10 career
life-calendar --birthdate 1995-03-15 --add-milestone "Got married" 2022-09-20 family
```

### Load sample milestones

```bash
life-calendar --birthdate 1995-03-15 --sample-milestones
```

### View a specific year in detail

```bash
life-calendar --birthdate 1995-03-15 --year-detail 25
```

### Export to file

```bash
life-calendar --birthdate 1995-03-15 --stats --export my-life.txt
```

### Plain text (no colors)

```bash
life-calendar --birthdate 1995-03-15 --no-color
```

## Features

- 🟩 **Life grid** — Every week of your life at a glance
- 📊 **Statistics** — Heartbeats, breaths, sleep days, meals, seasons
- 🏆 **Milestones** — Mark important life events on the grid
- 📈 **Progress bar** — See what percentage of your life is behind you
- 🎨 **Color output** — Beautiful terminal rendering with ANSI colors
- 📁 **Export** — Save output to a text file
- 🔧 **Zero dependencies** — Pure Python 3, no pip install needed
- 📂 **Persistent milestones** — Saved to `~/.life-calendar/milestones.json`

## Milestones

Milestones are stored in `~/.life-calendar/milestones.json` and persist between runs. You can also set a custom path:

```bash
export LIFE_CALENDAR_MILESTONES=/path/to/my-milestones.json
life-calendar --birthdate 1995-03-15
```

### Milestone categories

| Category   | Emoji |
|------------|-------|
| education  | 📚    |
| career     | 💼    |
| travel     | ✈️    |
| family     | 👨‍👩‍👧   |
| health     | 💪    |
| creative   | 🎨    |
| financial  | 💰    |
| personal   | ⭐    |

### Milestones file format

```json
{
  "milestones": [
    {
      "name": "Graduated college",
      "date": "2017-06-15",
      "category": "education",
      "emoji": "🎓"
    },
    {
      "name": "First job",
      "date": "2018-01-10",
      "category": "career",
      "emoji": "💼"
    }
  ]
}
```

## Contributing

Contributions are welcome! Here are some ways to help:

- 🐛 Report bugs by opening an issue
- 💡 Suggest features or improvements
- 🔧 Submit pull requests
- 🌍 Add translations or locale support
- 📖 Improve documentation

### Development

```bash
git clone https://github.com/IndraTensei/life-calendar.git
cd life-calendar
python3 life_calendar.py --birthdate 2000-01-01 --stats --sample-milestones
```

## License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  Made with ☕ and a sense of urgency about the passage of time.
</p>
