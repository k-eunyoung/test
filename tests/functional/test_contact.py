import json

from django.core import mail
from django.test import tag

from tests.support import pages as P
from tests.support.compat import FormSubmission
from tests.support.factories import contact_input
from tests.support.params import rows
from tests.support.seed import SeededTestCase


def _payload(given):
    """행의 입력 덮어쓰기로 문의 입력을 만든다(`subject_length`는 그 길이의 Subject)."""
    overrides = dict(given.get("input", {}))
    length = overrides.pop("subject_length", None)
    if length:
        overrides["subject"] = "x" * length
    return contact_input(**overrides)


class ContactTests(SeededTestCase):
    # 기능: 문의 폼의 입력칸 · 라벨 · 드롭다운 · F-CONTACT-001 · T-CONTACT-001-FUNC-001
    @tag("F-CONTACT-001")
    def test_form_fields(self):
        for row in rows("contact", "T-CONTACT-001-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                # When
                response = self.act(row["when"], ctx)
                # Then
                self.assertEqual([list(f) for f in P.form_fields(response)], then["fields"])
                self.assertEqual(P.labels(response), then["labels"])
                self.assertEqual(P.select_options(response, "purpose"), then["purpose_options"])

    # 기능: 문의를 보내면 감사 화면이 뜬다 · F-CONTACT-002 · T-CONTACT-002-FUNC-001
    @tag("F-CONTACT-002")
    def test_valid_submission_shows_thanks(self):
        for row in rows("contact", "T-CONTACT-002-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                before = FormSubmission.objects.count()
                # When
                response = self.act(row["when"], ctx, data=_payload(row["given"]))
                # Then
                self.assertEqual(response.status_code, then["status"])
                self.assertIn(then["thanks"], P.visible_text(response))
                self.assertEqual(FormSubmission.objects.count() - before, then["saved"])

    # 기능: 입력 오류는 폼에 다시 알린다(Subject 오류만 문구가 보인다 — 원본 동작) · F-CONTACT-003 · T-CONTACT-003-FUNC-001
    @tag("F-CONTACT-003")
    def test_invalid_submission_shows_form_again(self):
        for row in rows("contact", "T-CONTACT-003-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                before = FormSubmission.objects.count()
                # When
                response = self.act(row["when"], ctx, data=_payload(row["given"]))
                # Then
                self.assertEqual(response.status_code, then["status"])
                self.assertFalse(P.thanks_shown(response))
                self.assertEqual(P.form_errors(response), then["errors"])
                self.assertEqual(FormSubmission.objects.count() - before, then["saved"])

    # 기능: 문의를 저장하고 알림 메일을 보낸다 · F-CONTACT-004 · T-CONTACT-004-FUNC-001
    @tag("F-CONTACT-004")
    def test_submission_is_saved_and_mailed(self):
        for row in rows("contact", "T-CONTACT-004-FUNC-001"):
            with self.subTest(row["case"]):
                then = row["then"]
                # Given
                ctx = self.arrange(row["given"])
                before = FormSubmission.objects.count()
                mail.outbox.clear()
                # When
                self.act(row["when"], ctx, data=_payload(row["given"]))
                # Then
                self.assertEqual(FormSubmission.objects.count() - before, then["saved"])
                saved = FormSubmission.objects.latest("id")
                self.assertEqual(json.loads(saved.form_data), then["form_data"])
                self.assertEqual(len(mail.outbox), 1)
                message = mail.outbox[0]
                self.assertEqual(
                    {"to": list(message.to), "subject": message.subject, "body": message.body}, then["mail"])
