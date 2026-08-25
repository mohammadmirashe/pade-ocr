from pade_ocr.cli import main


def test_cli_reports_missing_input(capsys, tmp_path) -> None:
    exit_code = main(["extract", str(tmp_path / "missing.pdf")])
    assert exit_code == 2
    assert "Input file not found" in capsys.readouterr().err


def test_cli_version(capsys) -> None:
    try:
        main(["--version"])
    except SystemExit as exc:
        assert exc.code == 0
    assert "0.1.0" in capsys.readouterr().out
