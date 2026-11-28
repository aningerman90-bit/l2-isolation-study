import argparse
from pathlib import Path


def interface_name(name):
    return "".join(name.casefold().split())


def read_interfaces(lines):
    interfaces = {}
    commands = None
    for raw_line in lines:
        line = " ".join(raw_line.casefold().split())
        if line.startswith("interface "):
            name = line.removeprefix("interface ")
            commands = interfaces.setdefault(interface_name(name), [])
        elif not line:
            continue
        elif line.startswith("!") or line in {"exit", "end"}:
            commands = None
        elif commands is not None:
            commands.append(line)
    return interfaces


def check_access_port(commands):
    # Учитываем последнее явное состояние в сохранённом блоке интерфейса.
    access = False
    protected = False
    for command in commands:
        if command.startswith(("switchport mode ", "no switchport mode")):
            access = command == "switchport mode access"
        if command in {"switchport protected", "no switchport protected"}:
            protected = command == "switchport protected"
    return access, protected


def main():
    parser = argparse.ArgumentParser(description="Проверить L2-изоляцию выбранных портов по текстовой конфигурации.")
    parser.add_argument("config", type=Path, help="Файл с конфигурацией Cisco Catalyst 2960 или Eltex MES1428")
    parser.add_argument("ports", nargs="+", help="Имена портов как в конфигурации, без слова interface")
    args = parser.parse_args()
    try:
        interfaces = read_interfaces(args.config.read_text(encoding="utf-8-sig").splitlines())
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    findings = []
    for name in args.ports:
        commands = interfaces.get(interface_name(name))
        if commands is None:
            findings.append((name, ["порт отсутствует в файле"]))
            continue
        access, protected = check_access_port(commands)
        missing = []
        if not access:
            missing.append("нет явного режима access")
        if not protected:
            missing.append("нет switchport protected")
        findings.append((name, missing))

    for name, missing in findings:
        print(f"{name}: {', '.join(missing) if missing else 'OK'}")
    return int(any(missing for _, missing in findings))


if __name__ == "__main__":
    raise SystemExit(main())
