from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table
from local_llm.config import (
    add_model_to_provider,
    add_provider,
    find_config,
    list_configured_models,
    model_exists,
    read_config,
    remove_model_from_provider,
    remove_provider,
    write_config
)
from local_llm.detector import scan_ports
from local_llm.providers import LMStudioProvider

__version__ = "1.0.0"

app = typer.Typer(
    name="localise-opencode",
    help="Auto-detect and configure local LLMs for opencode.",
    no_args_is_help=True
)
console = Console()

@app.command()
def version():
    """Show the version."""
    console.print(f"localise-opencode v{__version__}")
@app.command(name="v")
def version_alias():
    """Show the version (alias)."""
    version()

@app.command()
def detect(host: str = typer.Option("localhost", help="Host to scan"),
           timeout: float = typer.Option(2.0, help="Timeout in seconds")):
    """Detect running LM Studio servers."""
    console.print(f"[bold blue]Scanning for LM Studio on {host}...[/]")
    servers = scan_ports(host=host, timeout=timeout)

    if not servers:
        console.print("\n[yellow]No LM Studio servers found.[/]")
        console.print("[dim]Make sure LM Studio is running with a model loaded.[/]")
        raise typer.Exit(1)

    for server in servers:
        console.print(f"\n[green]✓ Found LM Studio at {server.base_url}[/]")
        console.print(f"  Models: {len(server.models)} available")

@app.command(name="list")
def list_models(host: str = typer.Option("localhost", help="Host to scan")):
    """List available models from detected servers."""
    console.print(f"[bold blue]Scanning for models on {host}...[/]")
    servers = scan_ports(host=host)

    if not servers:
        console.print("\n[yellow]No LM Studio servers found.[/]")
        raise typer.Exit(1)

    table = Table(title="\nAvailable Models")
    table.add_column("Model ID", style="cyan")

    for server in servers:
        for model in server.models:
            table.add_row(model)
    console.print(table)
@app.command(name="ls")
def ls_alias(host: str = typer.Option("localhost", help="Host to scan")):
    """List available models from detected servers (alias)."""
    list_models(host=host)

@app.command()
def add(model: str | None = typer.Argument(None, help="Model name to add"),
        host: str = typer.Option("localhost", help="LM Studio host"),
        port: int = typer.Option(1234, help="LM Studio port"),
        project_dir: Path | None = typer.Option(None, help="Project directory"),
        interactive: bool = typer.Option(False, "-i", "--interactive", help="Interactive mode")):
    """Add a local LLM model to opencode config."""
    provider = LMStudioProvider(host=host, port=port)

    if not provider.is_available():
        console.print(f"[red]✗ LM Studio not running at {provider.base_url}[/]")
        raise typer.Exit(1)

    available_models = provider.get_models()

    if not available_models:
        console.print("[yellow]No models loaded in LM Studio.[/]")
        raise typer.Exit(1)

    config_path = find_config(project_dir)

    if config_path:
        console.print(f"[dim]Using config: {config_path}[/]")
        config = read_config(config_path)
    else:
        config_path = Path.cwd() / "opencode.json"
        console.print(f"[dim]Creating config: {config_path}[/]")
        config = {"$schema": "https://opencode.ai/config.json"}

    if model == "all":
        added = 0
        skipped = 0
        for m in available_models:
            if not model_exists(config, provider.PROVIDER_NAME, m.id):
                config = add_provider(
                    config, provider.PROVIDER_NAME, provider.get_provider_config()
                )
                config = add_model_to_provider(config, provider.PROVIDER_NAME, m.id)
                added += 1
            else:
                skipped += 1

        write_config(config_path, config)
        console.print(f"\n[bold green]✓ Added {added} models to opencode config[/]")
        if skipped:
            console.print(f"[yellow]⚠ Skipped {skipped} already configured models[/]")
        raise typer.Exit(0)

    if interactive or model is None:
        console.print("\n[bold green]📦 Available models:[/]\n")

        for i, m in enumerate(available_models, 1):
            console.print(f"  {i}. {m.id}")

        choice = typer.prompt("\nSelect model number", type=int)

        if choice < 1 or choice > len(available_models):
            console.print("[red]Invalid selection.[/]")
            raise typer.Exit(1)

        selected_model = available_models[choice - 1].id
    else:
        selected_model = None
        for m in available_models:
            if m.id == model or model in m.id:
                selected_model = m.id
                break

        if not selected_model:
            console.print(f"[red]Model '{model}' not found.[/]")
            console.print("\nAvailable models:")
            for m in available_models:
                console.print(f"  - {m.id}")
            raise typer.Exit(1)

    if model_exists(config, provider.PROVIDER_NAME, selected_model):
        console.print(f"[yellow]⚠ Model '{selected_model}' is already in config.[/]")
        raise typer.Exit(0)

    config = add_provider(config, provider.PROVIDER_NAME, provider.get_provider_config())
    config = add_model_to_provider(config, provider.PROVIDER_NAME, selected_model)

    write_config(config_path, config)
    console.print(f"\n[bold green]✓ Added {selected_model} to opencode config[/]")

@app.command(name="remove")
def remove(target: str | None = typer.Argument(None, help="Model or provider to remove"),
           project_dir: Path | None = typer.Option(None, help="Project directory"),
           interactive: bool = typer.Option(False, "-i", "--interactive", help="Interactive mode")):
    """Remove a model or provider from opencode config."""
    config_path = find_config(project_dir)

    if not config_path:
        console.print("[yellow]No opencode.json found.[/]")
        raise typer.Exit(1)

    config = read_config(config_path)

    if interactive or target is None:
        configured_models = list_configured_models(config)

        if not configured_models:
            console.print("[yellow]No models configured in opencode.json.[/]")
            raise typer.Exit(1)

        console.print("\n[bold red]Configured models:[/]\n")

        for i, item in enumerate(configured_models, 1):
            console.print(f"  {i}. {item['provider']}/{item['model']}")

        choice = typer.prompt("\nSelect model number to remove", type=int)

        if choice < 1 or choice > len(configured_models):
            console.print("[red]Invalid selection.[/]")
            raise typer.Exit(1)

        selected = configured_models[choice - 1]
        provider_name = selected["provider"]
        model_id = selected["model"]

        confirm = typer.confirm(f"Remove {provider_name}/{model_id}?")
        if not confirm:
            console.print("[yellow]Cancelled.[/]")
            raise typer.Exit(0)

        config = remove_model_from_provider(config, provider_name, model_id)
        write_config(config_path, config)
        console.print(f"[green]✓ Removed {provider_name}/{model_id}[/]")
        return

    providers = config.get("provider", {})

    if target in providers:
        confirm = typer.confirm(f"Remove entire provider '{target}' and all its models?")
        if not confirm:
            console.print("[yellow]Cancelled.[/]")
            raise typer.Exit(0)

        config = remove_provider(config, target)
        write_config(config_path, config)
        console.print(f"[green]✓ Removed provider '{target}'[/]")
        return

    if "/" in target:
        parts = target.split("/", 1)
        provider_name = parts[0]
        model_id = parts[1]

        if provider_name not in providers:
            console.print(f"[yellow]Provider '{provider_name}' not found.[/]")
            raise typer.Exit(1)

        config = remove_model_from_provider(config, provider_name, model_id)
        write_config(config_path, config)
        console.print(f"[green]✓ Removed {provider_name}/{model_id}[/]")
        return

    for provider_name, provider_config in providers.items():
        models = provider_config.get("models", {})
        if target in models:
            config = remove_model_from_provider(config, provider_name, target)
            write_config(config_path, config)
            console.print(f"[green]✓ Removed {provider_name}/{target}[/]")
            return

    console.print(f"[yellow]Model or provider '{target}' not found.[/]")
    console.print("\nUse [bold]localise-opencode remove -i[/] for interactive mode.")
    raise typer.Exit(1)


@app.command()
def status(project_dir: Path | None = typer.Option(None, help="Project directory")):
    """Show current opencode configuration status."""
    config_path = find_config(project_dir)

    if not config_path:
        console.print("[yellow]No opencode.json found.[/]")
        console.print("\nRun [bold]localise-opencode add[/] to configure a model.")
        raise typer.Exit(1)

    config = read_config(config_path)
    console.print("[bold]Configuration:[/]\n")
    console.print(f"  Config file: {config_path}")

    configured_models = list_configured_models(config)
    if configured_models:
        console.print("\n  Configured models:")
        for item in configured_models:
            console.print(f"    - {item['provider']}/{item['model']}")
    else:
        console.print("\n  Configured models: [yellow]none[/]")

    providers = config.get("provider", {})
    if providers:
        console.print("\n  Providers:")
        for name, prov_config in providers.items():
            base_url = (
                prov_config.get("base_url")
                or prov_config.get("options", {}).get("baseURL", "N/A")
            )
            console.print(f"    - {name}: {base_url}")
    else:
        console.print("\n  Providers: [yellow]none[/]")

@app.command()
def test():
    """Run tests."""
    from typer.testing import CliRunner

    runner = CliRunner()
    results = []

    def run(name: str, args: list[str]):
        result = runner.invoke(app, args)
        passed = result.exit_code == 0
        status = "[green]✓[/]" if passed else "[red]✗[/]"
        console.print(f"  {status} {name}")
        if result.output:
            for line in result.output.strip().splitlines():
                console.print(f"    [dim]{line}[/]")
        if not passed and result.exception:
            console.print(f"    [red]{result.exception}[/]")
        console.print()
        results.append(passed)

    console.print("[bold]Running tests...[/]\n")

    run("--help", ["--help"])
    run("version", ["version"])
    run("detect", ["detect"])
    run("list", ["list"])
    run("status", ["status"])

    passed = sum(results)
    total = len(results)

    if passed == total:
        console.print(f"[bold green]All {total} tests passed![/]")
    else:
        console.print(f"[bold red]{passed}/{total} tests passed[/]")
        raise typer.Exit(1)

if __name__ == "__main__":
    app()