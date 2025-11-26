# Copyright (C) 2015-2021, Som Inc.
# Created by Som, Inc. <info@som.com>.
# This program is free software; you can redistribute it and/or modify it under the terms of GPLv2
import sys
sys.path.append('/som-qa/deps/som_testing')
from som_testing import som_db

result = som_db.query_wdb(sys.argv[1])
if result:
  print(result)
