package main

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"

	"github.com/haawklabs/afterstate/audit"
)

func writeEvidence(t *testing.T, observedState audit.State) string {
	t.Helper()
	contract := audit.Contract{
		Version:   audit.Version,
		Operation: audit.Reset,
		Rules: []audit.Rule{
			{Probe: "shm_file", Expectation: audit.Remove},
		},
	}
	fp, err := contract.Fingerprint()
	if err != nil {
		t.Fatalf("fingerprint: %v", err)
	}
	id := "11111111111111111111111111111111"
	mkBinding := func(seq int, phase string) audit.Binding {
		return audit.Binding{
			Session:    id,
			Attempt:    id,
			Contract:   fp,
			Generation: id,
			Sequence:   seq,
			Phase:      phase,
		}
	}
	ev := audit.Evidence{
		Version:     audit.Version,
		Contract:    contract,
		Source:      id,
		Destination: id,
		Prepared: audit.Receipt{
			Binding:      mkBinding(1, "prepared"),
			Status:       "complete",
			Observations: []audit.Observation{{Probe: "shm_file", State: audit.Matching}},
		},
		Transition: audit.Receipt{
			Binding:      mkBinding(2, "transitioned"),
			Status:       "complete",
			Observations: []audit.Observation{},
		},
		Observed: audit.Receipt{
			Binding:      mkBinding(3, "observed"),
			Status:       "complete",
			Observations: []audit.Observation{{Probe: "shm_file", State: observedState}},
		},
		Cleanup: audit.Receipt{
			Binding:      mkBinding(4, "cleaned"),
			Status:       "complete",
			Observations: []audit.Observation{},
		},
	}
	b, err := json.Marshal(ev)
	if err != nil {
		t.Fatalf("marshal: %v", err)
	}
	p := filepath.Join(t.TempDir(), "evidence.json")
	if err := os.WriteFile(p, b, 0o600); err != nil {
		t.Fatalf("write: %v", err)
	}
	return p
}

func TestEvaluateAfterstateCleanAndViolation(t *testing.T) {
	cleanPath := writeEvidence(t, audit.Absent)
	if code := run([]string{"evaluate-afterstate", "--input", cleanPath}); code != 0 {
		t.Fatalf("expected exit 0 for clean evidence, got %d", code)
	}

	violationPath := writeEvidence(t, audit.Matching)
	if code := run([]string{"evaluate-afterstate", "--input", violationPath}); code != 1 {
		t.Fatalf("expected exit 1 for surviving shm_file, got %d", code)
	}

	if code := run([]string{"bad-cmd"}); code != 2 {
		t.Fatalf("expected exit 2 for bad subcommand, got %d", code)
	}
}
