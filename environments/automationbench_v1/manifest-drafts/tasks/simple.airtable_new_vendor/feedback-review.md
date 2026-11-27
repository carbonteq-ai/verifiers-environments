# Public feedback review

The same valid create can duplicate the record in a batch or on retry. The public controls check both repeat paths. The native duplicate replay checks the success receipts for both named Airtable create calls. Both are accepted and change the simulator state independently. The existing wrong-service case isolates exact field values.
