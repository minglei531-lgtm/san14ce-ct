import xml.etree.ElementTree as E
r=E.parse(r'C:/Users/dell/Desktop/yx/SAN14CE传承版_实用修改合集_1.0.2.0.CT')
for e in r.iter('CheatEntry'):
 if e.findtext('ID') in ['8','9','40','10','11','12','13','14','15','16','17','18','19','20','21','22','41','42','43','44']:
  print(e.findtext('ID'),e.findtext('Description'),e.findtext('Address'),e.findtext('VariableType'))
