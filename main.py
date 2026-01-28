import argparse
from pathlib import Path

from address_map.input_parser import (
    DEFAULT_INPUT_FILEPATH,
    DEFAULT_RESULTS_FILEPATH,
    process_input_file,
    read_file,
)
from address_map.map_creator import plot


def main():
    parser = argparse.ArgumentParser(
        prog="Address Map",
        description="Address to coordinates on map",
        add_help=True,
    )

    subparsers = parser.add_subparsers(
        dest="command",
        title="commands",
        required=True,
    )

    # init
    p_init = subparsers.add_parser(
        "init", help="Get coords for all records and put in separate file. Use to preserve initial file unchanged"
    )
    p_init.add_argument("file", nargs="?", help="Input file (won't be changed)")

    # update
    p_update = subparsers.add_parser("update", help="Update coords where missing inplace (make changes in file)")
    p_update.add_argument("file", nargs="?", help="File to work with")

    # plot
    p_plot = subparsers.add_parser("plot", help="Plot map from results")
    p_plot.add_argument("file", nargs="?", help="File to work with")

    args = parser.parse_args()

    if args.command == "init":
        filepath = Path(args.file) if args.file else DEFAULT_INPUT_FILEPATH
        save_filepath = Path(args.file) if args.file else DEFAULT_RESULTS_FILEPATH        
        print(f"INIT. Read '{filepath}'. Save to '{save_filepath}'")
        process_input_file(filepath, save_filepath)

    elif args.command == "update":
        filepath = Path(args.file) if args.file else DEFAULT_RESULTS_FILEPATH
        print(f"UPDATE. Read '{filepath}'. Save to '{filepath}'")
        process_input_file(filepath, filepath)

    elif args.command == "plot":
        filepath = Path(args.file) if args.file else DEFAULT_RESULTS_FILEPATH
        print(f"PLOT. From '{filepath}'")
        main_records, other_records = read_file(filepath)
        plot(main_records, other_records)


if __name__ == "__main__":
    main()
