import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import prior_art as art


class LiteratureTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.folder=self.root/'literature'
        self.folder.mkdir()
        self.paper=dict(doi='10.1234/TEST',title='Heat sink spacing',year=2020,
                        overlap=['heat'],terms=[],abstract=False)

    def cache(self,source,**entry):
        art.path_for(self.folder,source,'thermal').write_text(json.dumps(entry))

    def test_merge_and_provenance(self):
        self.cache('Crossref',papers=[self.paper],retrieved='2020')
        self.cache('OpenAlex',papers=[dict(self.paper,doi='https://doi.org/10.1234/test',
                   url='https://openalex.org/W1',citations=12)],retrieved='2021',error='TimeoutError')
        self.cache('arXiv',papers=[],retrieved='2022')
        self.cache('Zenodo',error='HTTPError')
        refs=art.collect(self.folder,'thermal',dict(feature='bare'))
        self.assertEqual([s['status'] for s in refs['searches']],['available','cached after error','empty','failed'])
        p,=refs['papers']
        self.assertEqual(p['featureTerms'],['spacing'])
        self.assertEqual(p['origins'][1]['citations'],12)
        self.assertEqual(p['url'],'https://doi.org/10.1234/test')

    def test_review_bound_to_sources_and_study(self):
        refs=art.collect(self.folder,'thermal',None)
        review=dict(id='QWX-1',novelty='Unresolved')
        art.bind(self.folder,review,refs)
        self.assertEqual(review['novelty'],'Unresolved')
        (self.root/'reports').mkdir()
        (self.root/'reports'/'summary.json').write_text(json.dumps(dict(
            studies=dict(thermal=dict(review=review,refs=refs)))))
        args=(self.root,'thermal','Previously established','Reviewer','Example rationale')
        for bad in ([],['javascript:alert(1)'],[refs['patentSearch']]):
            with self.assertRaises(ValueError):
                art.assess(*args,bad)
        art.assess(*args,['https://patents.google.com/patent/US123456A/en'])
        fresh=dict(review)
        art.bind(self.folder,fresh,refs)
        self.assertEqual(fresh['novelty'],'Previously established')
        art.bind(self.folder,review,dict(refs,query='changed'))
        self.assertEqual(review['novelty'],'Unresolved')

    def test_atom_and_missing_doi(self):
        body=b'<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/1234.1234</id><title>Heat sinks</title></entry></feed>'
        with patch.object(art,'download',return_value=body):
            entry=art.fetch('arXiv','thermal')
        self.assertEqual(entry['papers'][0]['url'],'https://arxiv.org/abs/1234.1234')
        self.assertEqual(entry['papers'][0]['doi'],'')
        self.assertEqual(len(entry['responseSHA256']),64)

    def test_nasa_topics(self):
        art.nasa.cache_clear()
        self.addCleanup(art.nasa.cache_clear)
        body=json.dumps(dict(dataset=[dict(title=t,landingPage='https://data.nasa.gov/item')
            for t in ('Solar telescope imaging','Roman telescope survey')])).encode()
        with patch.object(art,'download',return_value=body) as fetch:
            self.assertEqual(len(art.fetch(art.NASA,'roman')['papers']),1)
            self.assertFalse(art.fetch(art.NASA,'wise')['papers'])
            fetch.assert_called_once()


if __name__=='__main__':
    unittest.main()
