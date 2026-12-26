-- MDKR LEGENDARY all-AP titles. Catalog snapshot: 2026-12-27 KST, 1253 charts.
-- No changes to submissions, rankings, points, or existing title conditions.
BEGIN;
CREATE TABLE IF NOT EXISTS public.mdkr_title_required_charts (
  chart_id text PRIMARY KEY,
  level integer NOT NULL CHECK (level IN (11,12))
);
ALTER TABLE public.mdkr_title_required_charts ENABLE ROW LEVEL SECURITY;
REVOKE ALL ON public.mdkr_title_required_charts FROM PUBLIC, anon, authenticated;

INSERT INTO public.mdkr_title_required_charts (chart_id, level) VALUES
  ('3-3:3', 11),
  ('95-5:2', 11),
  ('78-4:3', 11),
  ('43-78:3', 11),
  ('79-3:3', 11),
  ('61-1:2', 11),
  ('86-3:2', 11),
  ('43-52:2', 11),
  ('43-26:2', 11),
  ('103-5:2', 11),
  ('45-5:2', 11),
  ('77-5:2', 11),
  ('92-4:3', 11),
  ('36-2:3', 11),
  ('97-5:3', 11),
  ('34-1:3', 11),
  ('26-3:2', 11),
  ('33-11:2', 11),
  ('82-0:3', 11),
  ('86-5:2', 11),
  ('36-4:2', 11),
  ('69-4:3', 11),
  ('92-5:3', 11),
  ('94-0:2', 11),
  ('33-3:3', 11),
  ('74-4:2', 11),
  ('74-4:3', 11),
  ('78-8:3', 11),
  ('92-1:3', 11),
  ('34-4:3', 11),
  ('105-4:2', 11),
  ('83-2:2', 11),
  ('43-34:2', 11),
  ('34-2:3', 11),
  ('43-63:3', 11),
  ('47-3:3', 11),
  ('22-5:2', 11),
  ('72-5:2', 11),
  ('97-0:3', 11),
  ('19-5:2', 11),
  ('16-5:2', 11),
  ('102-4:3', 11),
  ('62-5:2', 11),
  ('92-0:2', 11),
  ('97-2:3', 11),
  ('29-1:3', 11),
  ('92-2:3', 11),
  ('68-2:3', 11),
  ('27-1:2', 11),
  ('97-4:2', 11),
  ('9-5:2', 11),
  ('43-48:2', 11),
  ('86-4:3', 11),
  ('72-2:3', 11),
  ('77-2:2', 11),
  ('38-2:3', 11),
  ('7-3:2', 11),
  ('43-33:3', 11),
  ('64-4:3', 11),
  ('10-2:2', 11),
  ('22-3:2', 11),
  ('83-0:2', 11),
  ('29-2:2', 11),
  ('99-3:2', 11),
  ('78-2:3', 11),
  ('85-4:2', 11),
  ('64-7:3', 11),
  ('0-45:3', 11),
  ('0-28:2', 11),
  ('46-3:3', 11),
  ('48-14:2', 11),
  ('36-0:2', 11),
  ('95-1:2', 11),
  ('53-0:3', 11),
  ('73-3:2', 11),
  ('10-5:2', 11),
  ('58-0:3', 11),
  ('53-3:3', 11),
  ('56-4:2', 11),
  ('43-22:2', 11),
  ('26-2:2', 11),
  ('19-1:2', 11),
  ('2-1:2', 11),
  ('43-16:2', 11),
  ('100-1:2', 11),
  ('67-0:3', 11),
  ('87-3:3', 11),
  ('94-5:2', 11),
  ('16-1:2', 11),
  ('72-3:2', 11),
  ('80-0:3', 11),
  ('43-13:3', 11),
  ('83-3:2', 11),
  ('12-3:2', 11),
  ('92-3:3', 11),
  ('31-5:3', 11),
  ('100-2:2', 11),
  ('83-1:3', 11),
  ('43-35:3', 11),
  ('43-80:2', 11),
  ('64-1:3', 11),
  ('74-3:3', 11),
  ('77-1:3', 11),
  ('43-40:2', 11),
  ('56-5:2', 11),
  ('84-3:2', 11),
  ('8-4:3', 11),
  ('24-2:3', 11),
  ('34-3:3', 11),
  ('68-4:3', 11),
  ('98-5:2', 11),
  ('26-5:2', 11),
  ('60-2:2', 11),
  ('97-1:2', 11),
  ('78-7:2', 11),
  ('45-1:3', 11),
  ('74-1:3', 11),
  ('100-4:3', 11),
  ('61-5:3', 11),
  ('34-5:2', 11),
  ('103-4:3', 11),
  ('97-3:2', 11),
  ('12-5:2', 11),
  ('43-71:2', 11),
  ('61-2:3', 11),
  ('43-75:3', 11),
  ('43-81:2', 11),
  ('66-7:2', 11),
  ('105-3:3', 11),
  ('66-5:3', 11),
  ('51-5:3', 11),
  ('46-5:3', 11),
  ('94-4:3', 11),
  ('100-5:3', 11),
  ('55-2:3', 11),
  ('86-1:2', 11),
  ('100-3:2', 11),
  ('84-2:2', 11),
  ('98-2:3', 11),
  ('43-52:3', 12),
  ('83-2:3', 12),
  ('50-4:3', 12),
  ('92-0:3', 12),
  ('22-1:3', 12),
  ('97-4:3', 12),
  ('43-53:3', 12),
  ('29-5:3', 12),
  ('72-3:3', 12),
  ('74-5:3', 12),
  ('97-1:3', 12),
  ('34-5:3', 12),
  ('97-3:3', 12),
  ('86-1:3', 12),
  ('100-3:3', 12)
ON CONFLICT (chart_id) DO UPDATE SET level = EXCLUDED.level;

-- This helper is called only by the existing SECURITY DEFINER title function.
-- Require the exact approved AP chart IDs, not a mere number of submissions.
CREATE OR REPLACE FUNCTION public.mdkr_title_all_ap(p_user_id uuid, p_min_level integer)
RETURNS boolean LANGUAGE sql STABLE SECURITY INVOKER SET search_path = '' AS $$
  SELECT p_user_id IS NOT NULL AND p_min_level IN (11,12)
    AND (SELECT count(DISTINCT c.level) FROM public.mdkr_title_required_charts c
         WHERE c.level BETWEEN p_min_level AND 12) = 13 - p_min_level
    AND NOT EXISTS (
      SELECT 1 FROM public.mdkr_title_required_charts c
      WHERE c.level BETWEEN p_min_level AND 12
      AND NOT EXISTS (
        SELECT 1 FROM public.submissions s
        WHERE s.user_id = p_user_id AND s.chart_id = c.chart_id
          AND s.level = c.level AND s.status = 'APPROVED'
          AND s.judge = 'AP' AND s.great = 0 AND s.miss = 0
      )
    );
$$;
REVOKE ALL ON FUNCTION public.mdkr_title_all_ap(uuid,integer) FROM PUBLIC, anon, authenticated;

-- Patch the installed function in place so other title rules and its signature
-- remain unchanged. Abort the transaction if the expected branch is not found.
DO $migration$
DECLARE
  v_def text;
  v_anchor constant text := $anchor$when c.rarity='LEGENDARY' then case c.name$anchor$;
  v_cases constant text := $cases$when c.rarity='LEGENDARY' then case c.name
   when 'PEROPERO' then public.mdkr_title_all_ap(p_user_id,12)
   when 'MUSE DASH' then public.mdkr_title_all_ap(p_user_id,11)$cases$;
BEGIN
  SELECT pg_get_functiondef('public.mdkr_available_titles(uuid)'::regprocedure) INTO v_def;
  IF strpos(v_def, v_cases) = 0 THEN
    IF strpos(v_def, $p$when 'PEROPERO'$p$) > 0 OR strpos(v_def, $m$when 'MUSE DASH'$m$) > 0 THEN
      RAISE EXCEPTION 'Unexpected existing MUSE DASH/PEROPERO rule: review before applying';
    END IF;
    IF (length(v_def)-length(replace(v_def,v_anchor,''))) <> length(v_anchor) THEN
      RAISE EXCEPTION 'Unexpected mdkr_available_titles definition: no changes applied';
    END IF;
    EXECUTE replace(v_def,v_anchor,v_cases);
  END IF;
END;
$migration$;

UPDATE public.mdkr_title_catalog SET description = 'Lv.12 전 채보 ALL PERFECT (HIDDEN 포함)'
WHERE id='legend_1' AND name='PEROPERO' AND rarity='LEGENDARY';
UPDATE public.mdkr_title_catalog SET description = 'Lv.11 및 Lv.12 전 채보 ALL PERFECT (HIDDEN 포함)'
WHERE id='legend_0' AND name='MUSE DASH' AND rarity='LEGENDARY';

DO $check$
BEGIN
  IF (SELECT count(*) FROM public.mdkr_title_catalog WHERE (id='legend_1' AND name='PEROPERO' OR id='legend_0' AND name='MUSE DASH') AND rarity='LEGENDARY') <> 2 THEN
    RAISE EXCEPTION 'Expected legendary title catalog rows missing';
  END IF;
  IF (SELECT count(*) FROM public.mdkr_title_required_charts WHERE level=11) < 139
     OR (SELECT count(*) FROM public.mdkr_title_required_charts WHERE level=12) < 15 THEN
    RAISE EXCEPTION 'Incomplete chart catalog';
  END IF;
END;
$check$;
COMMIT;

-- Verification: expected at initial install: 11=139, 12=15.
SELECT level,count(*) AS required_charts FROM public.mdkr_title_required_charts GROUP BY level ORDER BY level;
SELECT id,name,rarity,description FROM public.mdkr_title_catalog WHERE id IN ('legend_0','legend_1') ORDER BY id;
