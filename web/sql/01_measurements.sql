-- Watts, kWh and UTC. NULL or a missing live row means unknown. Apply once, for example in phpMyAdmin.

-- Latest live values, one row per field, such as pv, faults or car.soc. The value is JSON.
CREATE TABLE live (
    field VARCHAR(32) CHARACTER SET ascii NOT NULL PRIMARY KEY,
    value TEXT NOT NULL,
    time DATETIME NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5-minute averages, keyed by the interval's start.
CREATE TABLE buckets (
    time DATETIME NOT NULL PRIMARY KEY,
    pv_a DOUBLE, pv_b DOUBLE, pv DOUBLE, ac DOUBLE, consumption DOUBLE,
    grid DOUBLE, battery DOUBLE, external DOUBLE, battery_soc DOUBLE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Energy of one Europe/Berlin date.
CREATE TABLE days (
    date DATE NOT NULL PRIMARY KEY,
    pv_kwh DOUBLE, feed_in_kwh DOUBLE, consumption_kwh DOUBLE,
    grid_draw_kwh DOUBLE, external_kwh DOUBLE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
