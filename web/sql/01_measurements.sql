-- Watts, kWh and UTC. NULL means unknown. Apply once, for example in phpMyAdmin.

-- Latest inverter values, one row.
CREATE TABLE live_house (
    id TINYINT NOT NULL PRIMARY KEY,
    time DATETIME NOT NULL,
    pv_a DOUBLE, pv_b DOUBLE, pv DOUBLE, ac DOUBLE, consumption DOUBLE,
    grid DOUBLE, battery DOUBLE, external DOUBLE, battery_soc DOUBLE,
    inverter VARCHAR(64),
    faults TEXT,
    pv_kwh DOUBLE, feed_in_kwh DOUBLE, consumption_kwh DOUBLE,
    grid_draw_kwh DOUBLE, external_kwh DOUBLE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Latest car values, one row. The charge level has a time of its own.
CREATE TABLE live_car (
    id TINYINT NOT NULL PRIMARY KEY,
    time DATETIME NOT NULL,
    name VARCHAR(64),
    connected BOOLEAN,
    charging BOOLEAN,
    power DOUBLE,
    soc DOUBLE,
    soc_time DATETIME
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
