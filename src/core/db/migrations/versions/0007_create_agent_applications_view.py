"""create agent_applications view unifying Tier 2 (dhlgh_applications) and Tier 1 (applications)

Revision ID: 0007
Revises: 0006
Create Date: 2026-12-06
"""

from alembic import op

revision = "0007"
down_revision = "0006"
branch_labels = None
depends_on = None

# Frozen 26-column contract for src/agent/data.py:
#   - 13 core fields (planning_authority, application_ref, site_address,
#     site_county, development_description, application_type,
#     planning_status_current, date_received, decision, decision_date,
#     decision_due_date, official_detail_url, source_system)
#   - 10 extra fields already selected via APP_COLUMNS (id, grant_date,
#     withdrawn_date, expiry_date, fi_request_date, fi_received_date,
#     appeal_ref_number, appeal_status, appeal_decision, appeal_decision_date)
#   - 3 explicit capability flags (has_appeal_tracking, has_geometry,
#     has_decision_reasons)
#
# Tier 2 (dhlgh_applications) takes precedence over Tier 1 (applications) on
# (planning_authority, application_ref) if a county is later promoted to DHLGH.
# site_county derivation mirrors src/pipelines/normalize.py::_derive_county().
CREATE_VIEW_SQL = """
CREATE OR REPLACE VIEW agent_applications AS
SELECT
    d.id,
    d.planning_authority,
    d.application_ref,
    d.site_address,
    btrim(
        regexp_replace(
            d.planning_authority,
            '\\s+(City and County Council|City Council|County Council)$',
            '',
            'i'
        )
    ) AS site_county,
    d.development_description,
    d.application_type,
    d.planning_status_current,
    d.date_received,
    d.decision,
    d.decision_date,
    d.decision_due_date,
    d.official_detail_url,
    d.source_system,
    d.grant_date,
    d.withdrawn_date,
    d.expiry_date,
    d.fi_request_date,
    d.fi_received_date,
    d.appeal_ref_number,
    d.appeal_status,
    d.appeal_decision,
    d.appeal_decision_date,
    TRUE AS has_appeal_tracking,
    (d.site_geometry IS NOT NULL) AS has_geometry,
    EXISTS (
        SELECT 1
          FROM decision_documents dd
         WHERE dd.planning_authority = d.planning_authority
           AND dd.application_ref = d.application_ref
           AND dd.status = 'validated'
    ) AS has_decision_reasons
FROM dhlgh_applications d

UNION ALL

SELECT
    a.id,
    a.planning_authority,
    a.application_ref,
    a.site_address,
    coalesce(
        nullif(btrim(a.site_county), ''),
        btrim(
            regexp_replace(
                a.planning_authority,
                '\\s+(City and County Council|City Council|County Council)$',
                '',
                'i'
            )
        )
    ) AS site_county,
    a.development_description,
    a.application_type,
    a.planning_status_current,
    a.date_received,
    CASE
        WHEN a.status_event_type = 'DECISION_REFUSED'
             OR lower(a.planning_status_current) = 'refused' THEN 'REFUSED'
        WHEN a.status_event_type = 'DECISION_GRANTED'
             OR lower(a.planning_status_current) = 'granted' THEN 'CONDITIONAL'
        ELSE NULL
    END::varchar AS decision,
    a.decision_date,
    a.decision_due_date,
    a.official_detail_url,
    a.source_system,
    NULL::date AS grant_date,
    NULL::date AS withdrawn_date,
    NULL::date AS expiry_date,
    NULL::date AS fi_request_date,
    NULL::date AS fi_received_date,
    NULL::varchar AS appeal_ref_number,
    NULL::varchar AS appeal_status,
    NULL::varchar AS appeal_decision,
    NULL::date AS appeal_decision_date,
    FALSE AS has_appeal_tracking,
    (a.site_geometry IS NOT NULL) AS has_geometry,
    EXISTS (
        SELECT 1
          FROM decision_documents dd
         WHERE dd.planning_authority = a.planning_authority
           AND dd.application_ref = a.application_ref
           AND dd.status = 'validated'
    ) AS has_decision_reasons
FROM applications a
WHERE NOT EXISTS (
    SELECT 1
      FROM dhlgh_applications d
     WHERE d.planning_authority = a.planning_authority
       AND d.application_ref = a.application_ref
)
"""


def upgrade() -> None:
    op.execute(CREATE_VIEW_SQL)


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS agent_applications")
