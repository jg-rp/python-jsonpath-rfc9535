API Docs
========

.. autofunction:: jsonpath_rfc9535.compile

.. autofunction:: jsonpath_rfc9535.find

.. autofunction:: jsonpath_rfc9535.findall

.. autofunction:: jsonpath_rfc9535.finditer

.. autofunction:: jsonpath_rfc9535.search

.. autoclass:: jsonpath_rfc9535.JSONPathEnvironment
    :members:

.. autoclass:: jsonpath_rfc9535.JSONPathQuery
    :members:

.. autotype:: jsonpath_rfc9535.Node

.. autoclass:: jsonpath_rfc9535.NodeList

.. autoclass:: jsonpath_rfc9535.JSONPathNode
    :members:

.. autoclass:: jsonpath_rfc9535.JSONPathNodeList
    :members:

.. autofunction:: jsonpath_rfc9535.check_iregexp

.. autofunction:: jsonpath_rfc9535.map_iregexp

Query resolvers
---------------

.. autoclass:: jsonpath_rfc9535.BasicResolverStrict
.. autoclass:: jsonpath_rfc9535.BasicResolverNative
.. autoclass:: jsonpath_rfc9535.BasicResolverAbstract
.. autoclass:: jsonpath_rfc9535.StandardResolverStrict
.. autoclass:: jsonpath_rfc9535.StandardResolverNative
.. autoclass:: jsonpath_rfc9535.StandardResolverAbstract

Function Extensions
-------------------

.. automodule:: jsonpath_rfc9535.functions
    :members:
    :member-order: bysource
    :show-inheritance:

Exceptions
----------

.. autoclass:: jsonpath_rfc9535.JSONPathError
    
.. autoclass:: jsonpath_rfc9535.DetailedJSONPathError
    :members:

.. autoclass:: jsonpath_rfc9535.JSONPathNameError
.. autoclass:: jsonpath_rfc9535.JSONPathSyntaxError
.. autoclass:: jsonpath_rfc9535.JSONPathIndexError
.. autoclass:: jsonpath_rfc9535.JSONPathTypeError
.. autoclass:: jsonpath_rfc9535.JSONPathOverflowError
.. autoclass:: jsonpath_rfc9535.JSONPathRecursionError