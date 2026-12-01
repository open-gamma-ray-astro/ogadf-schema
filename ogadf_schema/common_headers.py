from astropy.io.fits import BinTableHDU
from fits_schema.binary_table import BinaryTable
from fits_schema.header import HeaderSchema, HeaderCard

URL = 'https://github.com/open-gamma-ray-astro/gamma-astro-data-formats'
HDUVERS_03 = {'0.3', 'V0.3'}


class HDUClass(HeaderSchema):
    '''Minimum HDU* headers for this standard'''
    HDUCLASS = HeaderCard(allowed_values='GADF')
    HDUDOC   = HeaderCard(allowed_values=URL, case_insensitive=False)
    HDUVERS  = HeaderCard(allowed_values={'v0.2', '0.2'} | HDUVERS_03)


class _VersionedTable(BinaryTable):
    '''Select a GADF 0.3 schema for tables whose rules differ by version.'''

    @classmethod
    def validate_hdu(cls, hdu, onerror='raise'):
        schema = cls
        if (
            isinstance(hdu, BinTableHDU)
            and str(hdu.header.get('HDUVERS')).upper() in HDUVERS_03
        ):
            schema = cls._schema_v03(hdu.header)

        # Start after this class so the selected schema is validated only once.
        return super(_VersionedTable, schema).validate_hdu(hdu, onerror=onerror)


class CoordinateSystem(HeaderSchema):
    EQUINOX  = HeaderCard(type_=float, allowed_values=2000.0, required=False)
    RADECSYS = HeaderCard(type_=str, allowed_values={'ICRS', 'FK5'})


class EarthLocation(HeaderSchema):
    '''
    Header cards for the observatory location,
    optional as it might be a sattelite
    '''
    GEOLON = HeaderCard(required=False, type_=float)
    GEOLAT = HeaderCard(required=False, type_=float)
    ALTITUDE = HeaderCard(required=False, type_=float)


class TimeDefinition(HeaderSchema):
    '''
    Header keywords for the definition of time columns.
    All keywords are requred here.
    Add this to the headerschema when a table contains a time column
    '''
    MJDREFI = HeaderCard(required=True, type_=int)
    MJDREFF = HeaderCard(required=True, type_=float)
    TIMEUNIT = HeaderCard(required=True, type_=str, allowed_values=['s'])
    TIMESYS = HeaderCard(
        required=True, type_=str, allowed_values=['UT1', 'UTC', 'TAI', 'TT']
    )
    TIMEREF = HeaderCard(required=True, type_=str, allowed_values=[
        'LOCAL', 'SOLARSYSTEM', 'HELIOCENTRIC', 'GEOCENTRIC',
    ])


class TimeDefinitionV03(TimeDefinition):
    # GADF 0.3 references FITS 4.0 tables 30 and 31. Keep the legacy
    # TIMEREF spellings because GADF 0.3 still documents LOCAL as a default.
    TIMESYS = HeaderCard(allowed_values={
        'TAI', 'TT', 'TDT', 'ET', 'IAT', 'UT1', 'UTC', 'GMT', 'UT', 'GPS',
        'TCG', 'TCB', 'TDB', 'LOCAL',
    })
    TIMEREF = HeaderCard(allowed_values=TimeDefinition.TIMEREF.allowed_values | {
        'TOPOCENTER', 'GEOCENTER', 'BARYCENTER', 'RELOCATABLE', 'CUSTOM',
        'HELIOCENTER', 'GALACTIC', 'EMBARYCENTER', 'MERCURY', 'VENUS', 'MARS',
        'JUPITER', 'SATURN', 'URANUS', 'NEPTUNE',
    })


class Object(HeaderSchema):
    '''Name and coordinates of observerd object, if any'''
    OBJECT = HeaderCard(required=False, type_=str)
    RA_OBJ = HeaderCard(required=False, type_=float)
    DEC_OBJ = HeaderCard(required=False, type_=float)
