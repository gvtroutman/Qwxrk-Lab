"""Offline checks for public research listings and model handoff."""
import json
import unittest
from unittest.mock import patch
from io import BytesIO

import formal
import networks


class Networks(unittest.TestCase):
    def test_sci_question_only(self):
        digest = 'a'*64
        page = f'<h2><a href="/p/{digest}">A &amp; B</a><a class="tree-question" href="/p/{digest}">Test</a>'
        campaign, question = networks.parse('sciscape',page)['items']
        self.assertEqual(campaign['title'],'A & B')
        self.assertIsNone(campaign['citation'])
        self.assertEqual(question['citation'],'sci:sha256:'+digest)

    def test_problem_access(self):
        item = dict(problem_name='example',title='Test',access_notice='Invite only')
        listing = networks.parse('rStation',json.dumps(dict(data=dict(items=[item]))))
        self.assertIn('Invite only',listing['items'][0]['detail'])

    def test_pages(self):
        page = '<a href="/challenges/test"><h3>Test</h3></a><span>open</span></div><p>Hello</p><a href="/challenges?page=2">'
        self.assertTrue(networks.parse('Agentics',page)['more'])
        data = dict(projects=[dict(slug='owner/name',display_name='Test')],meta=dict(projects=dict(next_page=None)))
        listing = networks.parse('Zooniverse',json.dumps(data))
        self.assertFalse(listing['more'])
        self.assertEqual(listing['items'][0]['url'],'https://www.zooniverse.org/projects/owner/name')

    def test_invalid_requests(self):
        with patch('networks.build_opener') as opener:
            for source, page in [('https://example.org',1),('Agentics',-1),('Agentics',101)]:
                self.assertIn('error',networks.handle(dict(action='browse',source=source,page=page)))
            opener.assert_not_called()

    def test_review(self):
        with patch.object(formal,'AI','http://localhost:9000/v1'), patch('networks.build_opener') as opener:
            for model, choice in [('qwen3.5-9b-deepseek-v4-flash',dict(text='Draft')),('other',dict(message=dict(content='Draft')))]:
                with patch.object(formal,'MODEL',model):
                    opener.return_value.open.return_value=BytesIO(json.dumps(dict(choices=[choice])).encode())
                    self.assertEqual(networks.review('Test')['answer'],'Draft')
                    req=opener.return_value.open.call_args.args[0]
                    self.assertTrue(req.full_url.startswith('http://localhost:9000/v1/'))
                    self.assertNotIn('tools',json.loads(req.data))

class SubmissionTests(unittest.TestCase):
    def test_forum_requires_explicit_confirmation(self):
        import network_publish
        data=dict(action='post',problem='example',title='Question',content='Reviewed notes')
        with patch.object(network_publish,'station',return_value={'post_id':123}) as api:
            self.assertIn('error',networks.handle(data))
            api.assert_not_called()
            result=networks.handle(dict(data,confirm='Publish discussion'))
            self.assertEqual(result,dict(reference='123'))
            path,payload=api.call_args.args
            self.assertEqual(path,'posts')
            self.assertEqual(json.loads(payload),dict(problem_name='example',title='Question',content='Reviewed notes'))

    def test_manuscript_upload(self):
        import network_publish
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as temp, patch.object(network_publish,'station') as api:
            folder=Path(temp)
            meta=dict(problem_name='sample',statement_version=1,title='Study',abstract='Result',tags=['test'])
            (folder/'metadata.json').write_text(json.dumps(meta))
            (folder/'manuscript.md').write_text('Checked evidence')
            network_publish.manuscript(folder)
            path,body,kind=api.call_args.args
            self.assertEqual(path,'submissions')
            self.assertIn(b'Checked evidence',body)
            self.assertIn(json.dumps(meta).encode(),body)
            self.assertTrue(body.endswith(kind.split('boundary=')[1].encode()+b'--\r\n'))

    def test_draft_verification_before_upload(self):
        import network_publish
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as temp, patch.object(network_publish.subprocess,'check_output',return_value='owner'), patch.object(network_publish,'run') as run:
            def command(*args):
                if args[1]=='sign':
                    (Path(args[-1])/'bundle.zip').write_bytes(b'test')
            run.side_effect=command
            network_publish.publish_sci(Path(temp)/'draft','https://github.com/owner/archive')
            self.assertEqual([c.args[1] for c in run.call_args_list],['check','sign','verify','publish','submit'])
