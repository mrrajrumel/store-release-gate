PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS checklist_items (
    id INTEGER PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('android', 'apple')),
    check_key TEXT NOT NULL,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    requirement TEXT NOT NULL,
    severity TEXT NOT NULL CHECK (severity IN ('blocker', 'advisory')),
    source_url TEXT NOT NULL,
    UNIQUE (platform, check_key)
);

CREATE TABLE IF NOT EXISTS releases (
    id INTEGER PRIMARY KEY,
    platform TEXT NOT NULL CHECK (platform IN ('android', 'apple')),
    app_id TEXT NOT NULL,
    version TEXT NOT NULL,
    channel TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE TABLE IF NOT EXISTS check_results (
    release_id INTEGER NOT NULL REFERENCES releases(id) ON DELETE CASCADE,
    checklist_item_id INTEGER NOT NULL REFERENCES checklist_items(id),
    status TEXT NOT NULL DEFAULT 'pending'
        CHECK (status IN ('pending', 'passed', 'blocked', 'not_applicable')),
    evidence TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    PRIMARY KEY (release_id, checklist_item_id)
);

CREATE INDEX IF NOT EXISTS idx_checklist_items_platform
    ON checklist_items(platform, category, severity);

-- A check without a recorded result counts as pending, never as resolved.
DROP VIEW IF EXISTS release_gate_summary;
CREATE VIEW release_gate_summary AS
SELECT
    r.id AS release_id,
    r.platform,
    r.app_id,
    r.version,
    r.channel,
    r.created_at,
    COUNT(ci.id) AS total_checks,
    SUM(CASE WHEN ci.severity = 'blocker'
        AND COALESCE(cr.status, 'pending') NOT IN ('passed', 'not_applicable')
        THEN 1 ELSE 0 END) AS blockers_remaining,
    SUM(CASE WHEN ci.severity = 'advisory'
        AND COALESCE(cr.status, 'pending') NOT IN ('passed', 'not_applicable')
        THEN 1 ELSE 0 END) AS advisories_open
FROM releases AS r
JOIN checklist_items AS ci ON ci.platform = r.platform
LEFT JOIN check_results AS cr
    ON cr.release_id = r.id AND cr.checklist_item_id = ci.id
GROUP BY r.id;

-- Re-running init refreshes the wording and links of these checks by key.
INSERT INTO checklist_items
    (platform, check_key, category, title, requirement, severity, source_url)
VALUES
    ('android', 'android-signing', 'Build', 'Verify Play app signing',
     'Confirm the release artifact is signed with the expected upload key and Play App Signing is configured for the app.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/9842756'),
    ('android', 'android-artifact', 'Build', 'Validate release artifact',
     'Install and smoke-test the exact release AAB on supported devices; confirm package name, version code, and build provenance.',
     'blocker', 'https://developer.android.com/guide/app-bundle'),
    ('android', 'android-target-api', 'Build', 'Meet target API requirement',
     'Check the current Google Play target API level requirement and build the submitted app against the applicable API level.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/11926878'),
    ('android', 'android-permissions', 'Privacy', 'Review permissions and SDK access',
     'Inspect manifest permissions and third-party SDK behavior; remove unnecessary access and provide a user-facing purpose for sensitive permissions.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/9888170'),
    ('android', 'android-data-safety', 'Privacy', 'Complete Data safety disclosures',
     'Reconcile the Data safety form with data collected, shared, secured, and deleted by the app and every included SDK.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/10787469'),
    ('android', 'android-privacy-policy', 'Privacy', 'Verify privacy policy',
     'Provide an accessible, active privacy policy in Play Console and in the app where required; ensure it accurately describes actual data practices.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/10144311'),
    ('android', 'android-content-rating', 'Policy', 'Complete content rating questionnaire',
     'Submit accurate content-rating answers for the current app version and review the resulting rating for each target territory.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/9859655'),
    ('android', 'android-app-access', 'Policy', 'Provide reviewer access instructions',
     'If any feature requires sign-in, membership, location, or other access, supply reliable review credentials and reproducible access steps in Play Console.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/9859455'),
    ('android', 'android-store-listing', 'Listing', 'Review listing and localized assets',
     'Verify title, short and full descriptions, screenshots, icon, feature graphic, translations, and claims match the submitted app.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/9866151'),
    ('android', 'android-store-presence', 'Listing', 'Check availability and audience settings',
     'Verify countries, device availability, target audience, and app access settings are intentional for this release.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/7550024'),
    ('android', 'android-billing', 'Policy', 'Validate payments and subscriptions',
     'Confirm digital goods use the applicable Play billing requirements and that prices, renewal terms, cancellation, and restore paths are accurate.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/10281818'),
    ('android', 'android-account-deletion', 'Privacy', 'Verify account deletion path',
     'If users can create accounts, provide the required in-app account deletion path and the associated external deletion resource.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/13327111'),
    ('android', 'android-testing-track', 'Testing', 'Complete required testing track',
     'Check the developer account''s current testing requirements and complete the required closed-testing track before production access.',
     'blocker', 'https://support.google.com/googleplay/android-developer/answer/14151465'),
    ('android', 'android-rollout', 'Release', 'Choose and verify rollout strategy',
     'Confirm production track, countries, staged rollout percentage, release notes, and managed publishing choice before review submission.',
     'advisory', 'https://support.google.com/googleplay/android-developer/answer/9859348'),
    ('android', 'android-prelaunch-report', 'Testing', 'Review pre-launch report',
     'Inspect Play Console pre-launch device results for crashes, accessibility issues, screenshots, and compatibility warnings.',
     'advisory', 'https://support.google.com/googleplay/android-developer/answer/9844486'),

    ('apple', 'apple-signing', 'Build', 'Verify distribution signing',
     'Confirm the archive uses the intended bundle identifier, distribution certificate, provisioning profile, and team.',
     'blocker', 'https://developer.apple.com/help/account/certificates/certificates-overview'),
    ('apple', 'apple-archive', 'Build', 'Validate archive and build metadata',
     'Validate the exact archive in Xcode Organizer; confirm bundle ID, version, build number, supported devices, and architectures.',
     'blocker', 'https://developer.apple.com/help/app-store-connect/manage-builds/upload-builds/'),
    ('apple', 'apple-platform-requirements', 'Build', 'Meet current SDK and platform requirements',
     'Check Apple''s current SDK submission requirements and verify the submitted build uses a supported Xcode and SDK version.',
     'blocker', 'https://developer.apple.com/news/upcoming-requirements/'),
    ('apple', 'apple-review-guidelines', 'Policy', 'Review App Review Guidelines',
     'Check the current guidelines for the app''s functionality, content, user-generated content, privacy, and business model.',
     'blocker', 'https://developer.apple.com/app-store/review/guidelines/'),
    ('apple', 'apple-privacy-labels', 'Privacy', 'Complete App Privacy details',
     'Reconcile the App Privacy responses with data collected by the app and all integrated SDKs, including linked data and tracking.',
     'blocker', 'https://developer.apple.com/app-store/app-privacy-details/'),
    ('apple', 'apple-privacy-policy', 'Privacy', 'Verify privacy policy URL',
     'Provide a working privacy policy URL in App Store Connect and make the policy accessible from within the app.',
     'blocker', 'https://developer.apple.com/app-store/review/guidelines/'),
    ('apple', 'apple-permissions', 'Privacy', 'Verify permission purpose strings',
     'Ensure every sensitive API use has a clear purpose string, is requested in context, and is necessary for the feature described.',
     'blocker', 'https://developer.apple.com/documentation/bundleresources/information-property-list'),
    ('apple', 'apple-account-deletion', 'Privacy', 'Implement in-app account deletion',
     'If users can create accounts, provide a discoverable in-app way to initiate account deletion.',
     'blocker', 'https://developer.apple.com/support/offering-account-deletion-in-your-app/'),
    ('apple', 'apple-review-access', 'Policy', 'Prepare App Review information',
     'Provide functioning demo credentials, contact details, and precise review notes for features that are not immediately accessible.',
     'blocker', 'https://developer.apple.com/help/app-store-connect/reference/app-review-information/'),
    ('apple', 'apple-metadata', 'Listing', 'Review listing metadata and screenshots',
     'Verify app name, subtitle, description, keywords, categories, localized screenshots, and promotional text accurately represent the build.',
     'blocker', 'https://developer.apple.com/help/app-store-connect/create-an-app-record/view-and-edit-app-information'),
    ('apple', 'apple-age-rating', 'Policy', 'Complete age rating questionnaire',
     'Answer the current age-rating questionnaire accurately for the content and functionality in this version.',
     'blocker', 'https://developer.apple.com/help/app-store-connect/manage-app-information/set-an-app-age-rating/'),
    ('apple', 'apple-export-compliance', 'Policy', 'Resolve export compliance',
     'Answer encryption and export compliance questions for the build and provide documentation or classification details when applicable.',
     'blocker', 'https://developer.apple.com/help/app-store-connect/manage-app-information/overview-of-export-compliance/'),
    ('apple', 'apple-in-app-purchase', 'Business', 'Validate in-app purchases',
     'Check product metadata, review status, pricing, purchase and restore flows, and required review screenshots for in-app purchases.',
     'blocker', 'https://developer.apple.com/help/app-store-connect/configure-in-app-purchase-settings/overview-for-configuring-in-app-purchases'),
    ('apple', 'apple-testflight', 'Testing', 'Review TestFlight feedback',
     'Test the release candidate on supported devices and review TestFlight crash reports and tester feedback before submission.',
     'advisory', 'https://developer.apple.com/help/app-store-connect/test-a-beta-version/testflight-overview/'),
    ('apple', 'apple-release-options', 'Release', 'Verify release and phased-release settings',
     'Choose manual or automatic release intentionally and confirm phased release settings and territory availability.',
     'advisory', 'https://developer.apple.com/help/app-store-connect/update-your-app/release-a-version-update-in-phases')
ON CONFLICT (platform, check_key) DO UPDATE SET
    category = excluded.category,
    title = excluded.title,
    requirement = excluded.requirement,
    severity = excluded.severity,
    source_url = excluded.source_url;
