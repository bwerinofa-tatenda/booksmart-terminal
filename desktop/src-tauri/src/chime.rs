//! The Watcher's clock arithmetic and boundary scheduler, ported.

#[cfg(test)]
mod tests {
    use super::*;
    use chrono::{NaiveDate, NaiveDateTime, NaiveTime};
    use std::sync::atomic::{AtomicU32, Ordering};
    use std::sync::{Arc, Mutex};
    use std::time::Duration;

    /// Builds a local wall-clock moment; the Watcher's model is naive wall time.
    fn at(y: i32, m: u32, d: u32, h: u32, min: u32, s: u32) -> NaiveDateTime {
        NaiveDate::from_ymd_opt(y, m, d)
            .expect("a valid test date")
            .and_hms_opt(h, min, s)
            .expect("a valid test time")
    }

    fn hm(hour: u32, minute: u32) -> NaiveTime {
        NaiveTime::from_hms_opt(hour, minute, 0).expect("a valid test time")
    }

    struct Hm {
        calls: Mutex<Vec<(NaiveDateTime, u32, f64)>>,
    }

    impl OnDue for Hm {
        fn on_due(&self, due: NaiveDateTime, missed: u32, late_seconds: f64) {
            self.calls.lock().unwrap().push((due, missed, late_seconds));
        }
    }

    struct FixedSource(u32);

    impl IntervalSource for FixedSource {
        fn interval(&self) -> u32 {
            self.0
        }
    }

    struct Holder(AtomicU32);

    impl Holder {
        fn new(interval: u32) -> Self {
            Self(AtomicU32::new(interval))
        }

        fn set(&self, interval: u32) {
            self.0.store(interval, Ordering::SeqCst);
        }
    }

    impl IntervalSource for Holder {
        fn interval(&self) -> u32 {
            self.0.load(Ordering::SeqCst)
        }
    }

    fn schedule(interval: u32) -> Scheduler<FixedSource, Hm> {
        Scheduler::new(Hm::default(), FixedSource(interval), Duration::from_millis(20))
    }

    fn schedule_with(holder: Holder) -> Scheduler<Holder, Hm> {
        Scheduler::new(Hm::default(), holder, Duration::from_millis(20))
    }

    // --- the grid -----------------------------------------------------------

    #[test]
    fn default_interval_is_half_an_hour() {
        assert_eq!(DEFAULT_INTERVAL_MINUTES, 30);
    }

    #[test]
    fn next_boundary_uses_the_hour_and_half_hour() {
        for (now, expected) in [
            (at(2026, 9, 28, 13, 59, 59), at(2026, 9, 28, 14, 0, 0)),
            (at(2026, 9, 28, 14, 0, 0), at(2026, 9, 28, 14, 30, 0)),
            (at(2026, 9, 28, 14, 29, 59), at(2026, 9, 28, 14, 30, 0)),
            (at(2026, 9, 28, 14, 30, 0), at(2026, 9, 28, 15, 0, 0)),
            (at(2026, 9, 28, 14, 31, 0), at(2026, 9, 28, 15, 0, 0)),
            (at(2026, 9, 28, 23, 45, 0), at(2026, 9, 29, 0, 0, 0)),
        ] {
            assert_eq!(next_boundary(now, 30).unwrap(), expected, "now {now}");
        }
    }

    #[test]
    fn next_boundary_other_intervals() {
        for (interval, now, expected) in [
            (15, at(2026, 9, 28, 14, 7, 0), at(2026, 9, 28, 14, 15, 0)),
            (15, at(2026, 9, 28, 14, 44, 0), at(2026, 9, 28, 14, 45, 0)),
            (20, at(2026, 9, 28, 14, 5, 0), at(2026, 9, 28, 14, 20, 0)),
            (20, at(2026, 9, 28, 14, 41, 0), at(2026, 9, 28, 15, 0, 0)),
            (60, at(2026, 9, 28, 14, 0, 0), at(2026, 9, 28, 15, 0, 0)),
            (60, at(2026, 9, 28, 14, 59, 59), at(2026, 9, 28, 15, 0, 0)),
        ] {
            assert_eq!(next_boundary(now, interval).unwrap(), expected, "now {now}");
        }
    }

    #[test]
    fn previous_boundary() {
        for (now, expected) in [
            (at(2026, 9, 28, 14, 0, 0), at(2026, 9, 28, 14, 0, 0)),
            (at(2026, 9, 28, 14, 29, 30), at(2026, 9, 28, 14, 0, 0)),
            (at(2026, 9, 28, 14, 30, 0), at(2026, 9, 28, 14, 30, 0)),
            (at(2026, 9, 28, 0, 5, 0), at(2026, 9, 28, 0, 0, 0)),
        ] {
            assert_eq!(previous_boundary(now, 30).unwrap(), expected, "now {now}");
        }
    }

    #[test]
    fn seconds_until_counts_down_to_the_next_bell() {
        let now = at(2026, 9, 28, 14, 25, 30);
        let until = seconds_until(now, 30).expect("a next bell exists");

        assert!(
            (until - 270.0).abs() < 1.0,
            "14:25:30 is 270 s from the half hour, got {until}"
        );
    }

    #[test]
    fn preview_boundaries_lists_the_next_three() {
        let moments = preview_boundaries(at(2026, 9, 28, 14, 7, 0), 30, 3).unwrap();
        let shown: Vec<String> = moments.iter().map(|m| format_hhmm(m.time())).collect();
        assert_eq!(shown, ["14:30", "15:00", "15:30"]);
    }

    #[test]
    fn preview_boundaries_respects_other_intervals() {
        let moments = preview_boundaries(at(2026, 9, 28, 14, 7, 0), 15, 2).unwrap();
        let shown: Vec<String> = moments.iter().map(|m| format_hhmm(m.time())).collect();
        assert_eq!(shown, ["14:15", "14:30"]);
    }

    #[test]
    fn normalize_interval_clamps_into_range() {
        assert_eq!(normalize_interval(30), 30);
        assert_eq!(normalize_interval(0), 1);
        assert_eq!(normalize_interval(1000), MAX_INTERVAL_MINUTES);
        assert_eq!(normalize_interval(u32::MAX), MAX_INTERVAL_MINUTES);
    }

    #[test]
    fn format_countdown() {
        for (seconds, expected) in [
            (0.0, "00:00"),
            (59.4, "00:59"),
            (270.0, "04:30"),
            (1799.0, "29:59"),
            (3600.0, "1:00:00"),
            (14_400.0, "4:00:00"),
            (-12.0, "00:00"),
        ] {
            assert_eq!(format_countdown(seconds), expected, "seconds {seconds}");
        }
    }

    #[test]
    fn parse_hhmm_reads_the_watcher_formats() {
        assert_eq!(parse_hhmm("22:00"), Some(hm(22, 0)));
        assert_eq!(parse_hhmm("7:05"), Some(hm(7, 5)));
        assert_eq!(parse_hhmm(" 06:30 "), Some(hm(6, 30)));
        assert_eq!(parse_hhmm("22.00"), Some(hm(22, 0)));
        assert_eq!(parse_hhmm("24:00"), None);
        assert_eq!(parse_hhmm("12:60"), None);
        assert_eq!(parse_hhmm("noon"), None);
        assert_eq!(parse_hhmm(""), None);
    }

    #[test]
    fn format_hhmm_pads_the_hour() {
        assert_eq!(format_hhmm(&hm(7, 5)), "07:05");
    }

    #[test]
    fn quiet_hours_span_midnight() {
        for (moment, expected) in [
            (hm(23, 30), true),
            (hm(6, 59), true),
            (hm(7, 0), false),
            (hm(12, 0), false),
            (hm(21, 59), false),
            (hm(22, 0), true),
        ] {
            assert_eq!(in_quiet_hours(moment, hm(22, 0), hm(7, 0)), expected);
        }
    }

    #[test]
    fn quiet_hours_same_day_window() {
        for (moment, expected) in [
            (hm(9, 0), true),
            (hm(16, 59), true),
            (hm(17, 0), false),
            (hm(8, 59), false),
        ] {
            assert_eq!(in_quiet_hours(moment, hm(9, 0), hm(17, 0)), expected);
        }
    }

    #[test]
    fn quiet_hours_empty_window_is_never_quiet() {
        assert!(!in_quiet_hours(hm(10, 0), hm(10, 0), hm(10, 0)));
    }

    #[test]
    fn describe_interval() {
        for (interval, expected) in [
            (30, "on the hour and half hour"),
            (60, "on the hour"),
            (120, "every 2 hours on the hour"),
            (45, "every 45 minutes"),
            (1, "every 1 minutes"),
        ] {
            assert_eq!(describe_interval(interval), expected);
        }
    }

    // --- the scheduler ------------------------------------------------------

    impl Default for Hm {
        fn default() -> Self {
            Self {
                calls: Mutex::new(Vec::new()),
            }
        }
    }

    #[test]
    fn first_step_only_arms_the_grid() {
        let schedule = schedule(30);

        schedule.step(at(2026, 9, 28, 14, 7, 0));

        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 14, 30, 0)));
        assert_eq!(schedule.interval_minutes(), 30);
    }

    #[test]
    fn step_fires_once_the_bell_time_arrives() {
        let schedule = schedule(30);
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        schedule.step(at(2026, 9, 28, 14, 30, 0));

        let fired = schedule.take_calls();
        assert_eq!(fired.len(), 1, "exactly one call: {fired:?}");
        assert_eq!(fired[0].0, at(2026, 9, 28, 14, 30, 0));
        assert_eq!(fired[0].1, 0, "nothing was missed");
    }

    #[test]
    fn the_same_moment_never_fires_twice() {
        let schedule = schedule(30);
        schedule.step(at(2026, 9, 28, 14, 7, 0));
        let moment = at(2026, 9, 28, 14, 30, 0);

        schedule.step(moment);
        schedule.step(moment);

        assert_eq!(schedule.take_calls().len(), 1);
    }

    #[test]
    fn a_long_gap_reports_the_late_call_and_the_missed_bells() {
        let schedule = schedule(30);
        schedule.step(at(2026, 9, 28, 13, 59, 0));
        schedule.step(at(2026, 9, 28, 14, 0, 0));

        schedule.step(at(2026, 9, 28, 16, 15, 0));

        let fired = schedule.take_calls();
        assert_eq!(fired.len(), 2, "{fired:?}");
        assert_eq!(fired[1].0, at(2026, 9, 28, 16, 0, 0), "the newest bell time");
        assert_eq!(fired[1].1, 3, "14:30, 15:00 and 15:30 went by unannounced");
        assert!((fired[1].2 - 900.0).abs() < 1.0, "late 15 min: {fired:?}");
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 16, 30, 0)));
    }

    #[test]
    fn waking_up_late_chimes_for_the_latest_bell_time() {
        let schedule = schedule(30);
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        schedule.step(at(2026, 9, 28, 15, 20, 0));

        let fired = schedule.take_calls();
        assert_eq!(
            fired[0].0,
            at(2026, 9, 28, 15, 0, 0),
            "the newest bell, not the stale one"
        );
        assert_eq!(fired[0].1, 0, "the first armed bell rolling over is missed");
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 30, 0)));
    }

    #[test]
    fn changing_the_interval_rebuilds_the_grid() {
        let holder = Holder::new(30);
        let schedule = schedule_with(holder.clone());
        schedule.step(at(2026, 9, 28, 14, 7, 0));
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 14, 30, 0)));

        holder.set(15);
        schedule.step(at(2026, 9, 28, 14, 8, 0));

        assert!(
            schedule.take_calls().is_empty(),
            "rebuilding the grid fires nothing"
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 14, 15, 0)));

        schedule.step(at(2026, 9, 28, 14, 15, 0));
        let fired = schedule.take_calls();
        assert_eq!(fired.len(), 1);
        assert_eq!(fired[0].0, at(2026, 9, 28, 14, 15, 0));
        assert_eq!(fired[0].1, 0);
    }

    #[test]
    fn a_skipped_slot_is_not_replayed_after_a_longer_interval() {
        let holder = Holder::new(30);
        let schedule = schedule_with(holder.clone());
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        holder.set(60);
        schedule.step(at(2026, 9, 28, 14, 8, 0));
        schedule.step(at(2026, 9, 28, 14, 30, 0));

        assert!(
            schedule.take_calls().is_empty(),
            "14:30 is behind the new grid, so nothing fires"
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 0, 0)));
    }

    #[test]
    fn a_failing_callback_does_not_break_the_schedule() {
        struct Exploding {
            calls: Mutex<Vec<NaiveDateTime>>,
        }
        impl OnDue for Exploding {
            fn on_due(&self, due: NaiveDateTime, _missed: u32, _late_seconds: f64) {
                self.calls.lock().unwrap().push(due);
                panic!("boo");
            }
        }
        let exploder = Arc::new(Exploding {
            calls: Mutex::new(Vec::new()),
        });
        let schedule = Scheduler::new(exploder.clone(), FixedSource(30), Duration::from_millis(20));
        schedule.step(at(2026, 9, 28, 14, 7, 0));

        // The chime thread runs step on its own loop and treats a panic in the
        // callback the way the Watcher does: logged, and the schedule keeps going.
        let caught = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            schedule.step(at(2026, 9, 28, 14, 30, 0));
        }));
        assert!(caught.is_ok(), "step must survive a failing callback");
        assert_eq!(
            exploder.calls.lock().unwrap().as_slice(),
            [at(2026, 9, 28, 14, 30, 0)]
        );
        assert_eq!(schedule.next_at(), Some(at(2026, 9, 28, 15, 0, 0)));
    }

    #[test]
    fn seconds_to_next_is_unknown_before_the_first_step() {
        let schedule = schedule(30);
        assert!(
            schedule
                .seconds_to_next(at(2026, 9, 28, 14, 0, 0))
                .is_none()
        );

        schedule.step(at(2026, 9, 28, 14, 7, 0));

        let to_next = schedule
            .seconds_to_next(at(2026, 9, 28, 14, 27, 0))
            .expect("the grid is armed");
        assert!(
            (to_next - 180.0).abs() < 1.0,
            "14:27 is 180 s from the half hour, got {to_next}"
        );
    }

    // --- the due handling ---------------------------------------------------

    fn due(h: u32, min: u32) -> NaiveDateTime {
        at(2026, 9, 28, h, min, 0)
    }

    #[test]
    fn skip_next_skips_even_under_mute() {
        assert_eq!(
            decide_due(true, true, None),
            DueOutcome::Skip,
            "skip is checked before mute, as the Watcher does"
        );
    }

    #[test]
    fn mute_governs_before_quiet() {
        assert_eq!(decide_due(false, true, Some("07:00")), DueOutcome::Muted);
    }

    #[test]
    fn quiet_suppresses_when_nothing_else_stops_the_bell() {
        assert_eq!(decide_due(false, false, Some("07:00")), DueOutcome::Quiet);
    }

    #[test]
    fn an_open_clock_plays() {
        assert_eq!(decide_due(false, false, None), DueOutcome::Play);
    }

    #[test]
    fn the_skip_line_is_the_watcher_wording() {
        assert_eq!(
            due_line(due(14, 30), 0, 0.0, DueOutcome::Skip, None, None),
            "skipped the 14:30 chime (Skip next was ticked)"
        );
    }

    #[test]
    fn the_muted_line_is_the_watcher_wording() {
        assert_eq!(
            due_line(due(14, 30), 0, 0.0, DueOutcome::Muted, None, None),
            "14:30 chime muted"
        );
    }

    #[test]
    fn the_quiet_line_names_the_end() {
        assert_eq!(
            due_line(due(23, 30), 0, 0.0, DueOutcome::Quiet, None, Some("07:00")),
            "23:30 chime suppressed - quiet hours until 07:00"
        );
    }

    #[test]
    fn the_played_line_carries_the_description() {
        assert_eq!(
            due_line(
                due(14, 30),
                0,
                0.0,
                DueOutcome::Play,
                Some("Bell (single strike), sine (soft), volume 46%"),
                None
            ),
            "14:30 chime played - Bell (single strike), sine (soft), volume 46%"
        );
    }

    #[test]
    fn the_missed_and_late_notes_fold_into_the_one_line() {
        let line = due_line(
            due(16, 0),
            3,
            900.0,
            DueOutcome::Play,
            Some("Bell (single strike)"),
            None,
        );
        assert_eq!(
            line,
            "3 chime(s) passed while the app was not watching (sleep or standby); the 16:00 chime is 15 min late - the app was not running then; 16:00 chime played - Bell (single strike)"
        );
    }

    #[test]
    fn a_small_late_gap_carries_no_note() {
        assert_eq!(late_note(due(14, 30), 90.0), None, "exactly 90 s is on time enough");
        assert_eq!(late_note(due(14, 30), 60.0), None);
        assert_eq!(
            late_note(due(16, 0), 900.0),
            Some("the 16:00 chime is 15 min late - the app was not running then".to_string())
        );
    }

    #[test]
    fn a_missed_count_names_what_went_by() {
        assert_eq!(missed_note(0), None);
        assert_eq!(
            missed_note(3),
            Some("3 chime(s) passed while the app was not watching (sleep or standby)".to_string())
        );
    }

    #[test]
    fn the_default_quiet_window_matches_the_watcher() {
        assert_eq!(DEFAULT_QUIET_START, hm(22, 0));
        assert_eq!(DEFAULT_QUIET_END, hm(7, 0));
    }
}
