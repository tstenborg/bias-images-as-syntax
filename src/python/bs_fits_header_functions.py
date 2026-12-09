"""
File: bs_fits_header_functions.py
Description: This script provides functions for working with FITS file headers.
"""

# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Travis Stenborg
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from typing import Any

from astropy.io import fits

# from typing import Protocol

# from astropy.io.fits import Header


# Internal sentinel used to distinguish between:
#
#     get_key(header, "KEY")
# and:
#     get_key(header, "KEY", default=None)
#
_MISSING = object()

# This script defines internal validation function:
#
#    _validate_key_name()
#
# and the public FITS file header functions:
#
#     del_key()
#     get_key()
#     key_exists()
#     rename_key()
#     set_key()


###############################################################################
###############################################################################


def _validate_key_name(key: str, parameter_name: str = "key") -> None:
    """
    Validate that a FITS header key name is a string of <= eight characters.

    Parameters
    ----------
    key : str
        FITS header key name.

    parameter_name : str, optional
        Parameter name used in exception messages.

    Returns
    -------
    None

    Raises
    ------
    TypeError
        Raised if ``key`` is not a string.

    KeyError
        Raised the key is longer than eight characters.
    """
    if not isinstance(key, str):
        raise TypeError(f"'{parameter_name}' must be a string.")

    if len(key) > 8:
        raise KeyError(f"'{parameter_name}' must be <= 8 characters long.")


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def del_key(header: fits.Header, key: str, missing_ok: bool = False) -> None:
    """
    Delete a FITS header key.

    Parameters
    ----------
    header : fits.Header
        A FITS header.

    key : str
        The name of a FITS header key to delete.

    missing_ok : bool, optional.
        If True, no exception is raised when the key isn't present.
        If False (the default), a KeyError is raised if the key doesn't exist.

    Returns
    -------
    None
        The header is modified in place.

    Raises
    ------
    KeyError
        Raised if the specified key isn't present and ``missing_ok=False``.

    TypeError
        Raised if ``key`` is not a string.
    """

    _validate_key_name(key)

    # Delete the key from the header.
    # N.B. Rely on Astropy to normalise FITS key case.
    try:
        del header[key]

    # Ignore missing keys if requested.
    except KeyError:
        if not missing_ok:
            raise


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def get_key(header: fits.Header, key: str, default: Any = _MISSING) -> Any:
    """
    Read the value of a FITS header key.

    Parameters
    ----------
    header : fits.Header
        A FITS header.

    key : str
        FITS header key to read.

    default : Any, optional
        Value to return if the key doesn't exist.
        If omitted, a KeyError is raised when the key isn't present.

    Returns
    -------
    Any
        The value associated with the specified key.

    Raises
    ------
    KeyError
        Raised if the key doesn't exist and no default value was supplied.

    TypeError
        Raised if ``key`` is not a string.
    """

    _validate_key_name(key)

    # Get the value of the specified FITS header key.
    # N.B. Rely on Astropy to normalise FITS key case.
    try:
        return header[key]

    # The key does not exist.
    except KeyError as exc:
        # Return the caller's default value, if supplied.
        if default is not _MISSING:
            return default

        raise KeyError(f"Header keyword '{key}' does not exist.") from exc


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def key_exists(header: fits.Header, key: str) -> bool:
    """
    Check if a FITS header key exists.

    Parameters
    ----------
    header : fits.Header
        A FITS header.

    key : str
        The name of a FITS header key.

    Returns
    -------
    bool
        True if the specified key is present.
        False otherwise.

    Raises
    ------
    TypeError
        Raised if ``key`` is not a string.
    """
    _validate_key_name(key)

    # Test if the key exists in the header.
    # N.B. Rely on Astropy to normalise FITS key case.
    return key in header


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def rename_key(
    header: fits.Header,
    old_key: str,
    new_key: str,
    missing_ok: bool = False,
    overwrite: bool = False,
) -> None:
    """
    Rename a FITS header key.

    Parameters
    ----------
    header : fits.Header
        A FITS header.

    old_key : str
        Existing FITS header key.

    new_key : str
        Replacement FITS header key name.

    missing_ok : bool, optional
        If True, no exception is raised when ``old_key`` does not exist.
        If False (the default), a KeyError is raised if ``old_key`` doesn't exist.

    overwrite : bool, optional
        If True, an existing ``new_key`` is replaced.
        If False (the default), a KeyError is raised if ``new_key`` already exists.

    Returns
    -------
    None
        The header is modified in place.

    Raises
    ------
    KeyError
        Raised if ``old_key`` doesn't exist and ``missing_ok=False``.
        Also raised if ``new_key`` already exists and ``overwrite=False``.

    TypeError
        Raised if ``old_key`` or ``new_key`` is not a string.
    """

    _validate_key_name(old_key, "old_key")
    _validate_key_name(new_key, "new_key")

    # Make renaming a key to itself a no-op, regardless of case.
    if old_key.upper() == new_key.upper():
        return

    # Ensure the source key exists.
    if old_key not in header:
        if missing_ok:
            return

        raise KeyError(f"Header keyword '{old_key}' does not exist.")

    # Prevent accidental overwriting unless explicitly requested.
    # N.B. If overwriting is enabled, card ordering may change because the
    #      destination keyword is deleted before renaming occurs.
    if new_key in header:
        if not overwrite:
            raise KeyError(f"Header keyword '{new_key}' already exists.")

        del header[new_key]

    # Rename the keyword.
    # N.B. Rely on Astropy to normalise FITS key case.
    header.rename_keyword(old_key, new_key)


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def set_key(  # pylint: disable=too-many-arguments
    header: fits.Header,
    key: str,
    value: Any,
    *,
    comment: str | None = None,
    before: str | None = None,
    after: str | None = None,
) -> None:
    """
    Create or update a FITS header key.

    Parameters
    ----------
    header : fits.Header
        A FITS header.

    key : str
        FITS header key to create or update.

    value : Any
        Value to assign to the key.

    comment : str or None, optional
        Optional FITS comment associated with the key.

    before : str or None, optional
        Insert the key immediately before the specified existing key.
        Unused if the key already exists.

    after : str or None, optional
        Insert the key immediately after the specified existing key.
        Unused if the key already exists.

    Returns
    -------
    None
        The header is modified in place.

    Raises
    ------
    TypeError
        Raised if ``key``, ``before`` or ``after`` is not a string.

    ValueError
        Raised if both ``before`` and ``after`` are specified.

    Exception
        Additional exceptions raised by Astropy may propagate.
    """

    _validate_key_name(key)
    if before is not None:
        _validate_key_name(before)
    if after is not None:
        _validate_key_name(after)

    # Astropy allows either 'before' or 'after', but not both.
    if before is not None and after is not None:
        raise ValueError("Only one of 'before' or 'after' may be specified.")

    # Create or update the key.
    header.set(
        keyword=key,  # N.B. Rely on Astropy to normalise FITS key case.
        value=value,
        comment=comment,
        before=before,
        after=after,
    )


###############################################################################
###############################################################################
