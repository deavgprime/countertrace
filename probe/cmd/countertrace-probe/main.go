// Command countertrace-probe evaluates afterstate/v1 evidence documents using
// github.com/haawklabs/afterstate/audit and preserves its exact exit codes.
package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"os"

	"github.com/haawklabs/afterstate/audit"
)

func run(args []string) int {
	if len(args) == 0 || args[0] != "evaluate-afterstate" {
		fmt.Fprintln(os.Stderr, "usage: countertrace-probe evaluate-afterstate --input <path>")
		return 2
	}
	fs := flag.NewFlagSet("evaluate-afterstate", flag.ContinueOnError)
	inputPath := fs.String("input", "", "path to afterstate/v1 evidence JSON")
	if err := fs.Parse(args[1:]); err != nil || *inputPath == "" {
		fmt.Fprintln(os.Stderr, "invalid arguments: --input is required")
		return 2
	}
	f, err := os.Open(*inputPath)
	if err != nil {
		fmt.Fprintln(os.Stderr, "failed to open evidence file")
		return 2
	}
	defer f.Close()

	ev, err := audit.DecodeEvidence(f)
	if err != nil {
		fmt.Fprintln(os.Stderr, err.Error())
		return 2
	}
	report, err := audit.Evaluate(ev)
	if err != nil {
		fmt.Fprintln(os.Stderr, err.Error())
		return 2
	}
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	if err := enc.Encode(report); err != nil {
		return 2
	}
	return report.ExitCode
}

func main() {
	os.Exit(run(os.Args[1:]))
}
