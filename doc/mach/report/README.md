[mach](../README.md) / **report**

# mach.report

how running work reports itself: the status a phase ends with, the progress readout a
command renders, and the results of a test run

| Module | |
| :--- | :--- |
| [`layout`](layout.md) | how every line a command prints for a person is laid out: results, rows of columns, bars, and the one written form of a duration, a size, a count and a commit |
| [`page`](page.md) | a page: what a command shows of one thing, held once and written either for a person or as records, so the text and the records cannot say different things |
| [`phase`](phase.md) | the status a phase ends with: accepted, rejected through diagnostics, or failed |
| [`readout`](readout.md) | the progress events a command reports, and the timed phase rows of a build unit |
| [`record`](record.md) | the report records: one emitter, two encodings |
| [`testrun`](testrun.md) | collected tests, the result of each run and the tally over a run's results |

