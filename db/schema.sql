create table pm(ts timestamptz, cell text, kpi text, value double precision, primary key(cell,kpi,ts));
create table alarms(ts timestamptz, cell text, alarm text, severity text, primary key(cell,alarm,ts));
create table config_changes(ts timestamptz, cell text, parameter text, old text, new text, actor text, primary key(cell,parameter,ts));
create table topology(cell text primary key, site text, agg_router text);
create table tickets(cell text, at timestamptz, body jsonb, primary key(cell,at));
create table audit(id bigserial primary key, ts timestamptz default now(), change_id text, actor text, step text, detail jsonb);
